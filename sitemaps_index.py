#!/usr/bin/env python
import os
import sys
from pprint import pprint
import json
import logging
import argparse
import datetime
from glob import glob

# Set up logging
logging.basicConfig(level=logging.INFO)


def build_sitemap(urls, sitemap_index, destination_directory, domain_name):
    """
    Génère un fichier sitemap XML au format standard
    
    Args:
        urls (list): Liste des URLs à inclure dans le sitemap
        sitemap_index (int): Numéro du sitemap pour le nom du fichier
    """
    if not urls:
        return
    
    # sitemap_filename = f"sitemap{sitemap_index}.xml"
    sitemap_filename = os.path.join(destination_directory, f"sitemap{sitemap_index}.xml")

    # En-tête XML et namespace pour sitemap
    xml_content = ['<?xml version="1.0" encoding="UTF-8"?>']
    xml_content.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
    
    # Date actuelle pour lastmod
    current_time = datetime.datetime.now().isoformat()
    current_time = current_time.split("T")[0]

    # Ajouter chaque URL
    for url in urls:
        # Nettoyer l'URL (enlever le ./ du début s'il existe)
        clean_url = url.lstrip('./')
        
        # Construire l'URL complète (vous pouvez modifier le domaine selon vos besoins)
        full_url = f"https://{domain_name}/{clean_url}"

        xml_content.append('  <url>')
        xml_content.append(f'    <loc>{full_url}</loc>')
        xml_content.append(f'    <lastmod>{current_time}</lastmod>')
        xml_content.append('    <changefreq>monthly</changefreq>')
        xml_content.append('    <priority>0.8</priority>')
        xml_content.append('  </url>')
    
    xml_content.append('</urlset>')
    
    # Écrire le fichier
    try:
        with open(sitemap_filename, 'w', encoding='utf-8') as f:
            f.write('\n'.join(xml_content))
        logging.info(f"Sitemap généré avec succès: {sitemap_filename} ({len(urls)} URLs)")
    except Exception as e:
        logging.error(f"Erreur lors de la génération du sitemap {sitemap_filename}: {e}")

def build_sitemap_index(destination_directory, total_sitemaps, domain_name):
    """
    Génère un fichier sitemap index qui liste tous les sitemaps
    
    Args:
        destination_directory (str): Répertoire de destination
        total_sitemaps (int): Nombre total de sitemaps générés
    """
    index_filename = "sitemap_index.xml"
    
    # En-tête XML et namespace pour sitemap index
    xml_content = ['<?xml version="1.0" encoding="UTF-8"?>']
    xml_content.append('<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
    
    # sitemap lastmod date format like 2025-08-29
    current_time = datetime.datetime.now().isoformat()
    current_time = current_time.split("T")[0]

    # Ajouter chaque sitemap (utiliser le nombre total au lieu de glob pour éviter les anciens fichiers)
    for i in range(1, total_sitemaps + 1):
        sitemap_url = f"https://{domain_name}/sitemap{i}.xml"
        xml_content.append('  <sitemap>')
        xml_content.append(f'    <loc>{sitemap_url}</loc>')
        xml_content.append(f'    <lastmod>{current_time}</lastmod>')
        xml_content.append('  </sitemap>')
    
    xml_content.append('</sitemapindex>')
    
    # Écrire le fichier
    try:
        with open(os.path.join(destination_directory, index_filename), 'w', encoding='utf-8') as f:
            f.write('\n'.join(xml_content))
        logging.info(f"Sitemap index généré avec succès: {index_filename} ({total_sitemaps} sitemaps)")
    except Exception as e:
        logging.error(f"Erreur lors de la génération du sitemap index: {e}")

def build_robots_txt(destination_directory, domain_name):
    """
    Génère un fichier robots.txt avec les directives appropriées
    
    Args:
        destination_directory (str): Répertoire de destination
    """
    robots_filename = "robots.txt"
    
    # Contenu du fichier robots.txt
    robots_content = [
        "User-agent: *",
        "Allow: /",
        "",
        "# Sitemap",
        f"Sitemap: {domain_name}/sitemap_index.xml",
        "",
        "# Crawl-delay pour éviter la surcharge du serveur",
        "Crawl-delay: 1",
        "",
        "# Disallow des fichiers techniques (optionnel)",
        "Disallow: /admin/",
        "Disallow: /private/",
        "Disallow: /*.json$",
        "Disallow: /*.xml$",
        "Allow: /sitemap*.xml$",
        "Allow: /sitemap_index.xml$"
    ]
    
    # Écrire le fichier
    try:
        with open(os.path.join(destination_directory, robots_filename), 'w', encoding='utf-8') as f:
            f.write('\n'.join(robots_content))
        logging.info(f"Fichier robots.txt généré avec succès: {robots_filename}")
    except Exception as e:
        logging.error(f"Erreur lors de la génération du fichier robots.txt: {e}")

def main(destination_directory, domain_name):
    logging.info(f"Project directory: {destination_directory}")
    logging.info(f"Destination directory: {destination_directory}")
    logging.info(f"Domain name: {domain_name}")
    cpt_files = 0
    cpt_sitemap = 1
    urls = []
    all_urls = []
    
    # Collecter toutes les URLs
    for root, dirs, files in os.walk(destination_directory):
        for filename in files:
            url = os.path.join(root, filename).replace(destination_directory, "")
            urls.append(url)
            if len(urls) >= 500:  # Utiliser len(urls) au lieu de cpt_files % 500
                all_urls.append(urls)
                urls = []
            cpt_files += 1
    
    # Ajouter les URLs restantes s'il y en a
    if urls:
        all_urls.append(urls)
    
    # Générer tous les sitemaps
    for i, urls_batch in enumerate(all_urls, 1):
        logging.info(f"create sitemap{i}.xml ({len(urls_batch)} URLs)")
        build_sitemap(urls_batch, i, destination_directory, domain_name)

    logging.info(f"Total files found: {cpt_files}")
    logging.info(f"Total sitemaps generated: {len(all_urls)}")
    
    # Générer l'index des sitemaps
    if all_urls:
        build_sitemap_index(destination_directory, len(all_urls), domain_name)

    # Générer le fichier robots.txt
    build_robots_txt(destination_directory, domain_name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Generate geolocalized static site ')
    parser.add_argument('project_directory', type=str,help='Project generated files directory')
    parser.add_argument('domain_name', type=str,help='Domain name for the site')
    args = parser.parse_args()
    main(args.project_directory, args.domain_name)
