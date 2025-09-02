#!/usr/bin/env python
import os
import sys
import shutil
from pprint import pprint
import json
import logging
import argparse
import datetime
import sqlite3
from jinja2 import Environment, FileSystemLoader
from utils.template import generate_pages, generate_villes
from utils.db import get_departements,get_top_villes_from_dept,get_top_villes_from_france,get_villes
from utils import jinja_markdown_spintax
from pathlib import Path
import time
from glob import glob
# Set up logging
logging.basicConfig(level=logging.INFO)


def init_project_structure(project_directory):
    """Initialise la structure du projet"""
    if not os.path.isdir(project_directory):
        os.makedirs(project_directory)
        logging.info(f"Created project directory: {project_directory}")
        os.makedirs(os.path.join(project_directory, "dist"))
        os.makedirs(os.path.join(project_directory, "templates"))
        logging.info("Created subdirectories: dist, templates")
    else:
        logging.info(f"Project directory already exists: {project_directory}")

    # delete destination content directory
    destination_directory = os.path.join(project_directory, "dist")
    if os.path.exists(destination_directory):
        for filename in os.listdir(destination_directory):
            file_path = os.path.join(destination_directory, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    import shutil
                    shutil.rmtree(file_path)
            except Exception as e:
                logging.error(f'Failed to delete {file_path}. Reason: {e}')
    else:
        os.makedirs(destination_directory)
        logging.info(f"Created destination directory: {destination_directory}")
    return destination_directory

def main(project_directory, template_directory,data_directory,main_keyword,domain_name,form_url):
    start = time.time()
    template_file_departement = "departement.html"
    template_file_ville = "ville.html"
    template_file_home = "home.html"
    business_files = {}
    json_files = glob(os.path.join(data_directory, "*.json"))
    for json_file in json_files:
        code_postal = json_file.split("/")[-1].split('-')[0]
        if code_postal not in business_files:
            business_files[code_postal] = []
        business_files[code_postal].append(json_file)
    print(f"Using template file: {template_file_departement}"   )
    # Configuration Jinja2
    env = Environment(loader=FileSystemLoader(str(template_directory)))
    template_departement = env.get_template(template_file_departement)
    template_ville = env.get_template(template_file_ville)
    template_home = env.get_template(template_file_home)
    logging.info("Starting the application...")
    top_villes_departement = {}
    departements = {}
    top_villes_from_france = get_top_villes_from_france()    
    arr_departements = get_departements()
    all_departements = [{"nom": dept['nom'], "slug_nom": dept['slug_nom'], "article_1": dept['article_1'], "article_2": dept['article_2']} for dept in arr_departements]
    context = {
        'title': f"{main_keyword} - {domain_name}",
        'top_departements': all_departements,
        "top_villes_from_france": top_villes_from_france,
        'form_url': form_url,
        'domain_name': domain_name,
                "current_year": datetime.datetime.now().year,
                "copyright_text": "Tous droits réservés",
                "legal_links": [
                    {"text": "Mentions légales", "url": "/mentions-legales.html"},
                    {"text": "Politique de confidentialité", "url": "/politique-confidentialite.html"}
                ]

    }

    destination_directory = init_project_structure(project_directory)
    
    home_rendered_html = template_home.render(context)
    output_file = os.path.join(project_directory, "dist", "index.html")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(home_rendered_html)

    """Fonction principale"""


    for dept in arr_departements:
        if dept['slug_nom']:
            slug_nom_departement = dept['slug_nom']
            departement_destination_directory = os.path.join(destination_directory,slug_nom_departement)
            if not os.path.exists(departement_destination_directory):
                os.makedirs(departement_destination_directory, exist_ok=True)

            top_villes_departement[dept['id']] = get_top_villes_from_dept(dept['id'],30,min_habitants=1000)
            
            departements[dept['id']] = dept
            template_data = {
                "title": f"{main_keyword} {dept['nom']} ({dept['code_departement']})",
                "departement": departements.get(dept['id'], {}),
                "top_villes_from_france": top_villes_from_france,
                "departements_limitrophes": dept.get('adjacences', []),
                "top_villes_departement": top_villes_departement.get(dept['id'], []),
                "main_keyword": main_keyword,
                "domain_name": domain_name,
                "current_year": datetime.datetime.now().year,
                "copyright_text": "Tous droits réservés",
                "legal_links": [
                    {"text": "Mentions légales", "url": "/mentions-legales.html"},
                    {"text": "Politique de confidentialité", "url": "/politique-confidentialite.html"}
                ]

            }
            html_output = template_departement.render(**template_data)
            output_file = os.path.join(departement_destination_directory, f"index.html")
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_output)
            print(f"Template département généré : {output_file}")            


    
    villes = get_villes(min_habitants=1000)
    arr_code_commune_INSEE = []
    cpt_villes = 0
    for row_ville in villes:
        # if row_ville['code_commune_INSEE'] in arr_code_commune_INSEE:
        #     continue
        cpt_villes += 1
        ville = dict(row_ville)
        arr_code_commune_INSEE.append(ville['code_commune_INSEE'])
        slug_ville = ville['slug_nom_commune']
        slug_nom_departement = ville['v_slug_nom_departement']
        ville_destination_directory = os.path.join(destination_directory,slug_nom_departement,slug_ville)
        # test if ville_destination_directory exists
        if not os.path.exists(ville_destination_directory):
            os.makedirs(ville_destination_directory, exist_ok=True)
            business_data=[]
            for business in business_files.get(ville['code_postal'], []):
                with open(business, "r", encoding='utf-8') as f:
                    data = json.load(f)
                    items = data['tasks'][0]['result'][0]['items'] if 'tasks' in data and 'result' in data['tasks'][0] and 'items' in data['tasks'][0]['result'][0] else []
                    if items:
                        business_data.extend(items)

            content_template = os.path.join(project_directory, "content_template.md")
            # test if content_template exists
            if not os.path.exists(content_template):
                print(f"Template not found: {content_template}")
                html_output=""
            else:                
                template_md = open(content_template, "r", encoding="utf-8").read()
                data = {
                    "city": ville['nom_commune'],
                    "dept_name": ville['v_nom_departement'],
                    "insee": ville['code_commune_INSEE'],
                    "dept_code": ville['code_departement'],
                    "postal_code": ville['code_postal'],
                    "lat": ville['latitude'],
                    "lon": ville['longitude'],
                    "region": ville['v_nom_region'],
                    "population": ville['v_nbr_habitants'],
                    "url_dept": f"/{ville['v_slug_departement']}/",
                    "villes_limitrophes": [f"{v['nom_commune']} ({int(v['road_distance_km'])} km)" for v in ville.get('villes_adjacentes', [])],
                    "form_url": form_url,
                    "domain_name": domain_name,
                    "current_year": datetime.datetime.now().year,
                    "copyright_text": "Tous droits réservés",
                    "legal_links": [
                        {"text": "Mentions légales", "url": "/mentions-legales.html"},
                        {"text": "Politique de confidentialité", "url": "/politique-confidentialite.html"}
                    ]


                }
                content_variation = jinja_markdown_spintax.generate_variations(template_md, data, n=1, base_seed=int(ville['code_postal']))
                content = next(content_variation)
                template_data = {
                    "title": f"{main_keyword} {ville['nom_commune']} ({ville['code_postal']})",
                    "departement": departements.get(ville['departement_id'], {}),
                    "ville": ville,
                    "content": jinja_markdown_spintax.md_to_html(content),
                    "top_villes_from_france": top_villes_from_france,
                    "villes_limitrophes": ville.get('villes_adjacentes', []),
                    "top_villes_departement": top_villes_departement.get(ville['departement_id'], []),
                    "main_keyword": main_keyword,
                    "business_data": business_data,
                    "form_url": form_url,
                    "domain_name": domain_name,
                    "current_year": datetime.datetime.now().year,
                    "copyright_text": "Tous droits réservés",
                    "legal_links": [
                        {"text": "Mentions légales", "url": "/mentions-legales.html"},
                        {"text": "Politique de confidentialité", "url": "/politique-confidentialite.html"}
                    ]
                }
                html_output = template_ville.render(**template_data)
            output_file = os.path.join(ville_destination_directory, f"index.html")
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_output)
            print(f"Template ville généré : {output_file}")

    # copy assets directory to destination_directory
    logging.info("Copying assets directory to destination directory")
    assets_dir = os.path.join(project_directory, "assets")
    assets_destination_dir = os.path.join(destination_directory, "assets")
    #create assets_destination_dir if not exists
    if not os.path.exists(assets_destination_dir):
        os.makedirs(assets_destination_dir)
    if os.path.exists(assets_dir):
        for item in os.listdir(assets_dir):
            s = os.path.join(assets_dir, item)
            d = os.path.join(assets_destination_dir, item)
            if os.path.isdir(s):
                shutil.copytree(s, d, False, None)
            else:
                shutil.copy2(s, d)
    logging.info("Application finished.")
    end = time.time()
    print(cpt_villes,"villes")
    logging.info(f"Total processing time: {end - start} seconds")

    
    
   



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate geolocalized static site ')
    parser.add_argument('project_directory', type=str,help='Project directory')
    parser.add_argument('template_directory', type=str,help='Template directory')
    parser.add_argument('data_directory', type=str,help='Business data directory')
    parser.add_argument('main_keyword', type=str,help='Main keyword for SEO')
    parser.add_argument('domain_name', type=str,help='Domain name for SEO')
    parser.add_argument('form_url', type=str,help='Form URL for SEO')
    args = parser.parse_args()
    main(args.project_directory, args.template_directory, args.data_directory, args.main_keyword, args.domain_name, args.form_url)
