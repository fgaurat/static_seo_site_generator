#!/usr/bin/env python
import os
import sys
from pprint import pprint
import json
import logging
import time

# Set up logging
logging.basicConfig(level=logging.INFO)

def main():
    start = time.time()
    form_url ="https://www.viteundevis.com/in/?pid=2217&c=144"
    domain_name="loxa-ascenseur.com"
    project_dir = "loxa-ascenseur.com"
    destination_dir = f"{project_dir}/dist"
    data_dir = "data/installateur-monte-escalier"
    template_dir = "./templates/monte-escalier"
    # template_dir = "./templates/test"
    main_keyword = "installateur monte escalier"
    semantic_field = "semantic-installateur-monte-escalier.json"
    auteur= "John Doe"
    directeur_publication = "Jean Claude Banon"
    email_auteur= "jcb@loxa-ascenseur.com"
    email_directeur_publication = "jcb@loxa-ascenseur.com"
    hebergement = "planethoster"

    # run script run.py with args project_dir and template_dir

    # Génération du contenu
    # os.system(f"python main_content.py {project_dir} {template_dir} {data_dir} '{main_keyword}' '{semantic_field}' --max-workers 6")

    # Récupération des images
    # os.system(f"python dl_images.py {project_dir} {data_dir}")

    # Génération du site
    cmd = f"python run.py {project_dir} {template_dir} {data_dir} '{main_keyword}' '{domain_name}' '{form_url}'"
    os.system(cmd)

    # Génération des pages statiques
    cmd = f"python static_pages.py {project_dir} {template_dir} '{main_keyword}' '{domain_name}' '{form_url}' '{auteur}' '{directeur_publication}' '{email_auteur}' '{email_directeur_publication}' '{hebergement}'"
    os.system(cmd)

    # Génération des sitemaps et robots?txt
    cmd = f"python sitemaps_index.py {destination_dir} {domain_name}"
    os.system(cmd)


    # Zip using command like that : 
    os.chdir(destination_dir)
    os.system(f"zip -r ../../{domain_name}.zip .")


    end = time.time()
    logging.info(f"Process completed in {end - start} seconds.")

if __name__ == '__main__':
    main()