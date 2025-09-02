#!/usr/bin/env python
from glob import glob
import argparse
from openai import AzureOpenAI
import os
import sys
from pprint import pprint
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
from utils.db import get_villes
# Set up logging
# logging.basicConfig(level=logging.INFO)




# model_name = "gpt-4.1"

deployment_1 = "gpt-4.1"
deployment_2 = "gpt-4.1-2"

client_1 = AzureOpenAI(

)

client_2 = AzureOpenAI(

)

client_3 = AzureOpenAI(

)

client_4 = AzureOpenAI(

)

client_5 = AzureOpenAI(

)

client_6 = AzureOpenAI(

)

clients = [(client_1, deployment_1), (client_2, deployment_2), (client_3, deployment_1), (client_4, deployment_2), (client_5, deployment_1), (client_6, deployment_1)]

def process_ville(args):
    """Fonction worker pour traiter une ville avec un client spécifique"""
    ville, client, deployment, destination_directory, data_directory, main_keyword, semantic_data, ville_index, total_villes = args
    
    file_path = os.path.join(
        destination_directory, f"{ville['code_postal']}-{ville['slug_nom_commune']}.md")
    
    # check if file exists
    if os.path.exists(file_path):
        return f"Skipped: {ville['nom_commune']}"
    
    # Charger les données business pour cette ville
    json_files = glob(os.path.join(data_directory, "*.json"))
    business_files = {}
    for json_file in json_files:
        code_postal = json_file.split("/")[-1].split('-')[0]
        if code_postal not in business_files:
            business_files[code_postal] = []
        business_files[code_postal].append(json_file)

    business_data = []
    for business in business_files.get(ville['code_postal'], []):
        with open(business, "r", encoding='utf-8') as f:
            data = json.load(f)
            items = data['tasks'][0]['result'][0]['items'] if 'tasks' in data and 'result' in data[
                'tasks'][0] and 'items' in data['tasks'][0]['result'][0] else []
            if items:
                business_data.extend(items)
    
    prompt = f"""Ecris en markdown des informations sur la ville de {ville['nom_commune']}.
                Utilise des titres et des sous-titres pour structurer le contenu.
                Utilise des listes à puces si cela est pertinent.
                Tu vas te focaliser sur le mot clef {main_keyword}, utilise le dans ta réponse ainsi que son champ sémantique : {semantic_data}.
                Voici quelques données brutes : {json.dumps(ville)}. 
                Voici des entreprises locales : {json.dumps(business_data)}. 
                Fais une description de la ville en utilisant ces données. 
                Fais une description d'environ 300 mots, en utilisant un langage naturel et engageant. 
                Mets en avant les points forts de la ville, son histoire, sa culture, son économie, ses attractions touristiques, etc. 
                Rédige comme un SEO et copywriter qui met en valeur les entreprises locales.
                En fin de texte, tu vas t'inspirer des people also ask (paas) de {semantic_data} pour faire une FAQ adapter ) la ville et ses entreprises.
                Ne mentionne pas que tu es une IA ou que tu utilises des données brutes. 
                Ne parle pas de ce que tu ne sais pas. 
                Ne mentionne pas le mot 'commune'.
                IMPORTANT:
                Ecris en markdown.
                """
    
    max_retries = 3
    retry_delay = 1  # secondes
    
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "Tu es un fin connaisseur des villes de France. Tu écris en markdown",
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
            if content is None:
                return f"Error: No content for {ville['nom_commune']}"
                
            os.makedirs(destination_directory, exist_ok=True)
            with open(file_path, "w", encoding='utf-8') as f:
                f.write(content)
            return f"Generated: {ville['nom_commune']}"
            
        except Exception as e:
            error_msg = str(e).lower()
            
            # Gestion spécifique des rate limits
            if "rate limit" in error_msg or "429" in error_msg or "quota" in error_msg:
                if attempt < max_retries - 1:
                    # Attendre plus longtemps en cas de rate limit
                    wait_time = retry_delay * (2 ** attempt)  # Backoff exponentiel
                    time.sleep(wait_time)
                    continue
                else:
                    return f"Error: Rate limit exceeded for {ville['nom_commune']}"
            
            # Autres erreurs
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                continue
            else:
                return f"Error: {ville['nom_commune']} - {str(e)}"
    
    return f"Error: Max retries exceeded for {ville['nom_commune']}"


def main(project_directory, template_directory, data_directory, main_keyword, semantic_field, max_workers=2):
    destination_directory = os.path.join(project_directory, "content")
    semantic_file = os.path.join(destination_directory, semantic_field)
    semantic_data = json.load(open(
        semantic_file, "r", encoding='utf-8')) if os.path.exists(semantic_file) else {}
    
    villes = get_villes(min_habitants=1000)
    os.makedirs(destination_directory, exist_ok=True)
    
    # Préparer les arguments pour chaque ville
    tasks = []
    num_clients = len(clients)
    
    for i, ville in enumerate(villes):
        # Répartir les villes entre tous les clients disponibles
        client, deployment = clients[i % num_clients]
            
        task_args = (
            ville, client, deployment, destination_directory, 
            data_directory, main_keyword, semantic_data, i, len(villes)
        )
        tasks.append(task_args)
    
    # Utiliser ThreadPoolExecutor avec le nombre de workers configuré
    max_workers = min(max_workers, num_clients, len(villes))  # Ne pas avoir plus de workers que nécessaire

    print(f"🚀 Démarrage du traitement de {len(villes)} villes avec {max_workers} workers ({num_clients} clients disponibles)")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Soumettre toutes les tâches
        futures = [executor.submit(process_ville, task) for task in tasks]
        
        # Collecter les résultats avec barre de progression
        results = []
        with tqdm(total=len(futures), desc="Traitement des villes", unit="ville") as pbar:
            for future in as_completed(futures):
                try:
                    result = future.result()
                    results.append(result)
                    
                    # Mettre à jour la description de la barre de progression
                    if result.startswith("Generated:"):
                        pbar.set_postfix(status="✅ Généré")
                    elif result.startswith("Skipped:"):
                        pbar.set_postfix(status="⏭️ Ignoré")
                    else:
                        pbar.set_postfix(status="❌ Erreur")
                    
                    pbar.update(1)
                    
                except Exception as e:
                    logging.error(f"Erreur dans le traitement: {str(e)}")
                    results.append(f"Error: {str(e)}")
                    pbar.set_postfix(status="❌ Erreur")
                    pbar.update(1)
    
    # Afficher un résumé
    generated_count = sum(1 for r in results if r.startswith("Generated:"))
    skipped_count = sum(1 for r in results if r.startswith("Skipped:"))
    error_count = sum(1 for r in results if r.startswith("Error:"))
    
    # logging.info(f"Traitement terminé - Générés: {generated_count}, Ignorés: {skipped_count}, Erreurs: {error_count}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Generate geolocalized static site ')
    parser.add_argument('project_directory', type=str,
                        help='Project directory')
    parser.add_argument('template_directory', type=str,
                        help='Template directory')
    parser.add_argument('data_directory', type=str,
                        help='Business data directory')
    parser.add_argument('main_keyword', type=str, help='Main keyword for SEO')
    parser.add_argument('semantic_field', type=str,
                        help='Semantic field for SEO')
    parser.add_argument('--max-workers', type=int, default=2,
                        help='Nombre maximum de workers parallèles (défaut: 2 pour respecter les rate limits)')
    args = parser.parse_args()
    main(args.project_directory, args.template_directory,
         args.data_directory, args.main_keyword, args.semantic_field, args.max_workers)
