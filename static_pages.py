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
from openai import AzureOpenAI
from jinja2 import Environment, FileSystemLoader
from utils import jinja_markdown_spintax


# Set up logging
logging.basicConfig(level=logging.INFO)

deployment = ""

client = AzureOpenAI(
    api_version="",
    azure_endpoint="",
    api_key="",
)

def gen_contact():
    pass

def gen_mention_legales(domain_name, email_auteur, email_directeur_publication, hebergement):
    prompt = f"""
    Générer un texte de mentions légales pour le site {domain_name} en markdown.
    Voici les informations:
    Auteur : {email_auteur}
    Directeur de publication : {email_directeur_publication}
    Hébergement : {hebergement}
    IMPORTANT: écris directement en markdown, pas dans un bloc de code.
"""
    response = client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": "Tu es spécialiste des mentions légales pour de nombreux sites web. Tu écris en markdown",
            },
            {
                "role": "user",
                "content": prompt,
            }
        ],
        max_completion_tokens=13107,
        temperature=0.7,
        top_p=1.0,
        frequency_penalty=0.0,
        presence_penalty=0.0,
        model=deployment
    )
    
    content = response.choices[0].message.content
    return content

def gen_politique_de_confidentialite(domain_name, email_auteur, email_directeur_publication, hebergement):
    prompt = f"""
    Générer un texte de politique de confidentialité pour le site {domain_name} en markdown.
    Voici les informations:
    Auteur : {email_auteur}
    Directeur de publication : {email_directeur_publication}
    Hébergement : {hebergement}
    IMPORTANT: écris directement en markdown, pas dans un bloc de code.
    """
    response = client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": "Tu es spécialiste des politiques de confidentialité pour de nombreux sites web. Tu écris en markdown",
            },
            {
                "role": "user",
                "content": prompt,
            }
        ],
        max_completion_tokens=13107,
        temperature=0.7,
        top_p=1.0,
        frequency_penalty=0.0,
        presence_penalty=0.0,
        model=deployment
    )

    content = response.choices[0].message.content
    return content


def gen_plan_site_html(domain_name):
    pass

def gen_qui_sommes_nous(project_directory, template_directory,  main_keyword, domain_name, form_url, email_auteur, email_directeur_publication, hebergement):
    prompt = f"""
    Générer un texte markdown "Qui sommes-nous ?" pour le site {domain_name}
    Mot-clé principal : {main_keyword}
    URL du formulaire : {form_url}
    Auteur : {email_auteur}
    Directeur de publication : {email_directeur_publication}
    Hébergement : {hebergement}
    IMPORTANT: écris directement en markdown, pas dans un bloc de code.
        
    """
    response = client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": "Tu es spécialiste des pages 'Qui sommes-nous ?' pour de nombreux sites web. Tu écris en markdown",
            },
            {
                "role": "user",
                "content": prompt,
            }
        ],
        max_completion_tokens=13107,
        temperature=0.7,
        top_p=1.0,
        frequency_penalty=0.0,
        presence_penalty=0.0,
        model=deployment
    )

    content = response.choices[0].message.content
    return content

def main(project_directory, template_directory,  main_keyword, domain_name, form_url, email_auteur, email_directeur_publication, hebergement):

    start = time.time()
    template_file_content = "content.html"
    env = Environment(loader=FileSystemLoader(str(template_directory)))
    template_content = env.get_template(template_file_content)

    # page_contact = ""
    # page_mention_legales = ""
    # page_plan_site_html = ""
    # page_politique_de_confidentialite = ""
    # page_qui_sommes_nous = ""
    
    # result_mention_legales = gen_mention_legales(domain_name, email_auteur, email_directeur_publication, hebergement)
    # print(result_mention_legales)
    template_data = {
        "main_keyword": main_keyword,
        "form_url": form_url,
        "domain_name": domain_name
    }

    qui_sommes_nous = gen_qui_sommes_nous(project_directory, template_directory,  main_keyword, domain_name, form_url, email_auteur, email_directeur_publication, hebergement)
    template_data['title']=f"Qui sommes-nous ? - {domain_name}"
    template_data['content']=jinja_markdown_spintax.md_to_html(qui_sommes_nous)
    html_output = template_content.render(**template_data)    
    qsm_file = f"{project_directory}/dist/qui-sommes-nous.html"
    print(qsm_file)
    with open(qsm_file, "w", encoding="utf-8") as f:
        f.write(html_output)

    mention_legales = gen_mention_legales(domain_name, email_auteur, email_directeur_publication, hebergement)
    template_data['title']=f"Mentions légales - {domain_name}"
    template_data['content']=jinja_markdown_spintax.md_to_html(mention_legales)
    html_output = template_content.render(**template_data)    
    ml_file = f"{project_directory}/dist/mentions-legales.html"
    print(ml_file)
    with open(ml_file, "w", encoding="utf-8") as f:
        f.write(html_output)

    politique_confidentialite = gen_politique_de_confidentialite(domain_name, email_auteur, email_directeur_publication, hebergement)
    template_data['title']=f"Politique de confidentialité - {domain_name}"
    template_data['content']=jinja_markdown_spintax.md_to_html(politique_confidentialite)
    html_output = template_content.render(**template_data)    
    pc_file = f"{project_directory}/dist/politique-confidentialite.html"
    print(pc_file)
    with open(pc_file, "w", encoding="utf-8") as f:
        f.write(html_output)

    end = time.time()
    logging.info(f"Total processing time: {end - start} seconds")

    
    
   



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate geolocalized static site ')
    parser.add_argument('project_directory', type=str,help='Project directory')
    parser.add_argument('template_directory', type=str,help='Template directory')
    parser.add_argument('main_keyword', type=str,help='Main keyword for SEO')
    parser.add_argument('domain_name', type=str,help='Domain name for SEO')
    parser.add_argument('form_url', type=str,help='Form URL for SEO')
    parser.add_argument('auteur', type=str,help='Author for SEO')
    parser.add_argument('directeur_publication', type=str,help='Publication Director for SEO')
    parser.add_argument('email_auteur', type=str,help='Author email for SEO')
    parser.add_argument('email_directeur_publication', type=str,help='Publication Director email for SEO')
    parser.add_argument('hebergement', type=str,help='Hosting for SEO')

    args = parser.parse_args()
    main(args.project_directory, args.template_directory,  args.main_keyword, args.domain_name, args.form_url, args.email_auteur, args.email_directeur_publication, args.hebergement)