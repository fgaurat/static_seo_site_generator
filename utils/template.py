import os
import sys
from pprint import pprint
import json
import logging
import argparse
import datetime
import sqlite3
from jinja2 import Environment, FileSystemLoader



def generate_departements(regions, departements, villes, businesses, project_directory, template_directory,destination_directory):
    env = Environment(loader=FileSystemLoader(template_directory))
    # Génération des pages de departements
    if os.path.exists(os.path.join(template_directory, 'departement.html')):
        template_departement = env.get_template('departement.html')


def generate_villes(regions, departements, villes, businesses, project_directory, template_directory,destination_directory):
    env = Environment(loader=FileSystemLoader(template_directory))
    if os.path.exists(os.path.join(template_directory, 'ville.html')):
        template_ville = env.get_template('ville.html')
        for ville in villes[:5]:  # Limiter à 5 villes pour le test
            # get departement and region from ville
            departement = next((d for d in departements if d['id'] == ville['departement_id']), None)
            region = next((r for r in regions if r['id'] == ville['region_id']), None)
            if departement:
                ville['departement'] = departement
            if region:
                ville['region'] = region
            pprint(ville)
            ville_slug = ville.get('slug_nom_commune', f"{ville['slug_ville']}-{ville['id']}")
            output_file = os.path.join(destination_directory, f"{ville_slug}.html")
            template_data = {
                'ville': ville,
                'metaData': {
                    'title': f"{ville['nom_commune_complet']} - Guide géographique",
                    'description': f"Découvrez {ville['nom_commune_complet']}...",
                    'author': 'Guide Géographique France',
                    'siteName': 'Guide Géographique France'
                },
                'canonical': f"https://monsite.com/{ville['slug_ville']}.html",
                'current_year': datetime.datetime.now().year
            }            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(template_ville.render(**template_data))


def generate_pages(regions, departements, villes, businesses, project_directory, template_directory,destination_directory):
    """Génère les pages HTML à partir des données"""
    logging.info("Génération des pages HTML...")
    
    # Configuration Jinja2
    env = Environment(loader=FileSystemLoader(template_directory))
    
    # Génération des pages de régions
    if os.path.exists(os.path.join(template_directory, 'region.html')):
        template_region = env.get_template('region.html')
        
        for region in regions:
            # Récupérer les départements de cette région
            region_departements = [d for d in departements if d['region_id'] == region['id']]
            # Récupérer les villes de cette région
            region_villes = [v for v in villes if v['region_id'] == region['id']]
            
            region_data = {
                **region,
                'departements': region_departements,
                'communes': region_villes[:50],  # Limiter à 50 communes principales
                'principales_villes': region_villes[:10]  # Top 10 des villes
            }
            
            region_slug = region.get('slug_nom', f"region-{region['id']}")
            output_file = os.path.join(destination_directory, f"{region_slug}.html")
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(template_region.render(region=region_data))
            
            logging.info(f"Page région générée: {output_file}")
    
    # Génération des pages de villes
    if os.path.exists(os.path.join(template_directory, 'ville.html')):
        template_ville = env.get_template('ville.html')

        for ville in villes[:5]:  # Limiter à 5 villes pour le test
            ville_slug = ville.get('slug_nom_commune', f"{ville['slug_ville']}-{ville['id']}")
            output_file = os.path.join(destination_directory, f"{ville_slug}.html")
            template_data = {
                'ville': ville,
                'metaData': {
                    'title': f"{ville['nom_commune_complet']} - Guide géographique",
                    'description': f"Découvrez {ville['nom_commune_complet']}...",
                    'author': 'Guide Géographique France',
                    'siteName': 'Guide Géographique France'
                },
                'canonical': f"https://monsite.com/{ville['slug_ville']}.html",
                'current_year': '2025'
            }            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(template_ville.render(**template_data))
            
            logging.info(f"Page ville générée: {output_file}")
