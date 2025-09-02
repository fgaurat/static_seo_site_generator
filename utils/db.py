import os
import sys
from pprint import pprint
import json
import logging
import datetime
import sqlite3


def get_departements():
    """Récupère toutes les départements de la base"""
    logging.info("Récupération des départements...")
    departements = []
    with sqlite3.connect("db_villes.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        sql = """SELECT 
                d.id,
                d.nom,
                d.slug_nom,				
                d.article_1,				
                d.article_2,				
				d.code_departement,				
				d.nbr_habitants,				
                d_adjacent.id,
                d_adjacent.nom as adjacent_nom,
                d_adjacent.code_departement as adjacent_code_departement,
                d_adjacent.slug_nom as adjacent_slug_nom
            FROM departements d
            JOIN departements_adjacences da ON d.id = da.departement_id
            JOIN departements d_adjacent ON da.departement_adjacent_id = d_adjacent.id
            ORDER BY d.nom;
            """
        cursor.execute(sql)
        rows = cursor.fetchall()
        d = {}
        for row in rows:
            if row['slug_nom'] not in d:
                d[row['slug_nom']] = []
            d[row['slug_nom']].append(dict(row))

        for key, value in d.items():
            data = {}
            data['id'] = value[0]['id']
            data['nom'] = value[0]['nom']
            data['slug_nom'] = value[0]['slug_nom']
            data['nbr_habitants'] = value[0]['nbr_habitants']
            data['code_departement'] = value[0]['code_departement']
            data['adjacences'] = d[key]
            data['article_1'] = value[0]['article_1']
            data['article_2'] = value[0]['article_2']
            departements.append(data)

    return departements

def get_regions():
    """Récupère toutes les régions de la base"""
    logging.info("Récupération des régions...")
    with sqlite3.connect("db_villes.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM regions ORDER BY nom")
        regions = [dict(row) for row in cursor.fetchall()]
    return regions

def get_villes(min_habitants=0):
    """Récupère toutes les villes de la base avec leurs villes adjacentes regroupées
    
    Args:
        min_habitants (int): Nombre minimum d'habitants pour les villes principales et adjacentes
    """
    logging.info(f"Récupération des villes avec minimum {min_habitants} habitants...")
    with sqlite3.connect("db_villes.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        sql = """SELECT
            v.id as ville_id,
            v.departement_id,
            v.nom_commune,
            v.nom_departement as v_nom_departement,
            v.nom_region as v_nom_region,
            v.code_commune_INSEE,
            v.latitude,
            v.longitude,
            v.code_postal,
            v.nom_commune_postal as v_nom_commune_postal,
            v.nbr_habitants as v_nbr_habitants,
            v.slug_nom_commune,
            v.slug_nom_departement as v_slug_departement,
            v.code_departement,
            v.slug_nom_departement as v_slug_nom_departement,
            v_adjacente.id,
            v_adjacente.nbr_habitants,
            v_adjacente.nom_commune as adj_nom_commune,
            v_adjacente.slug_nom_commune as adj_slug_nom_commune,
            v_adjacente.slug_nom_region,
            v_adjacente.nom_region,
            v_adjacente.slug_nom_departement,
            v_adjacente.nom_departement,
            v_adjacente.code_commune_INSEE,
            v_adjacente.code_postal,
            v_adjacente.nom_commune_postal,
            v_adjacente.code_departement as adj_code_departement,
            va.distance_km as adj_distance_km,
            va.road_distance_km as adj_road_distance_km
        FROM villes v
        LEFT JOIN villes_adjacences va ON v.id = va.ville_id
        LEFT JOIN villes v_adjacente ON va.ville_adjacente_id = v_adjacente.id
            AND v_adjacente.nbr_habitants > ?
        WHERE CAST(v.code_departement AS INTEGER) < 96
        AND v.nbr_habitants > ?
        AND NOT (
            v.slug_nom_commune LIKE 'paris-%'
            OR v.slug_nom_commune LIKE 'lyon-%'
            OR v.slug_nom_commune LIKE 'marseille-%'
        )
        ORDER BY v.nom_commune;
        """
        cursor.execute(sql, (min_habitants, min_habitants))
        results = cursor.fetchall()
    
    # Le reste du code de regroupement reste identique
    villes_dict = {}
    
    for row in results:
        ville_id = row['ville_id']
        
        if ville_id not in villes_dict:
            villes_dict[ville_id] = {
                'ville_id': ville_id,
                'departement_id': row['departement_id'],
                'nom_commune': row['nom_commune'],
                'v_nom_departement': row['v_nom_departement'],
                'v_slug_departement': row['v_slug_departement'],
                'v_nom_region': row['v_nom_region'],
                'code_commune_INSEE': row['code_commune_INSEE'],
                "latitude": row['latitude'],
                "longitude": row['longitude'],
                'code_postal': row['code_postal'],
                'v_nom_commune_postal': row['v_nom_commune_postal'],
                'v_nbr_habitants': row['v_nbr_habitants'],
                'slug_nom_commune': row['slug_nom_commune'],
                'code_departement': row['code_departement'],
                'v_slug_nom_departement': row['v_slug_nom_departement'],
                'villes_adjacentes': []
            }
        
        if row['id'] is not None:
            ville_adjacente = {
                'id': row['id'],
                'nbr_habitants': row['nbr_habitants'],
                'nom_commune': row['adj_nom_commune'],
                'slug_nom_commune': row['adj_slug_nom_commune'],
                'slug_nom_region': row['slug_nom_region'],
                'nom_region': row['nom_region'],
                'slug_nom_departement': row['slug_nom_departement'],
                'nom_departement': row['nom_departement'],
                'code_commune_INSEE': row['code_commune_INSEE'],
                'code_postal': row['code_postal'],
                'nom_commune_postal': row['nom_commune_postal'],
                'code_departement': row['adj_code_departement'],
                'distance_km': row['adj_distance_km'],
                'road_distance_km': row['adj_road_distance_km']
            }
            villes_dict[ville_id]['villes_adjacentes'].append(ville_adjacente)
    
    return list(villes_dict.values())

def get_villes_by_departement(departement_id,min_habitants=0):
    """Récupère toutes les villes de la base avec leurs villes adjacentes regroupées
    
    Args:
        min_habitants (int): Nombre minimum d'habitants pour les villes principales et adjacentes
    """
    logging.info(f"Récupération des villes de département {departement_id} avec minimum {min_habitants} habitants...")
    with sqlite3.connect("db_villes.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        sql = """SELECT
            v.id as ville_id,
            v.departement_id,
            v.nom_commune,
            v.nom_departement as v_nom_departement,
            v.nom_region as v_nom_region,
            v.code_commune_INSEE,
            v.latitude,
            v.longitude,
            v.code_postal,
            v.nom_commune_postal as v_nom_commune_postal,
            v.nbr_habitants as v_nbr_habitants,
            v.slug_nom_commune,
            v.slug_nom_departement as v_slug_departement,
            v.code_departement,
            v.slug_nom_departement as v_slug_nom_departement,
            v_adjacente.id,
            v_adjacente.nbr_habitants,
            v_adjacente.nom_commune as adj_nom_commune,
            v_adjacente.slug_nom_commune as adj_slug_nom_commune,
            v_adjacente.slug_nom_region,
            v_adjacente.nom_region,
            v_adjacente.slug_nom_departement,
            v_adjacente.nom_departement,
            v_adjacente.code_commune_INSEE,
            v_adjacente.code_postal,
            v_adjacente.nom_commune_postal,
            v_adjacente.code_departement as adj_code_departement,
            va.distance_km as adj_distance_km,
            va.road_distance_km as adj_road_distance_km
        FROM villes v
        LEFT JOIN villes_adjacences va ON v.id = va.ville_id
        LEFT JOIN villes v_adjacente ON va.ville_adjacente_id = v_adjacente.id
            AND v_adjacente.nbr_habitants > ?
        WHERE CAST(v.code_departement AS INTEGER) < 96
        AND v.nbr_habitants > ?
        AND NOT (
            v.slug_nom_commune LIKE 'paris-%'
            OR v.slug_nom_commune LIKE 'lyon-%'
            OR v.slug_nom_commune LIKE 'marseille-%'
        )
        AND v.departement_id = ?
        ORDER BY v.nom_commune;
        """
        cursor.execute(sql, (min_habitants, min_habitants, departement_id))
        results = cursor.fetchall()
    
    # Le reste du code de regroupement reste identique
    villes_dict = {}
    
    for row in results:
        ville_id = row['ville_id']
        
        if ville_id not in villes_dict:
            villes_dict[ville_id] = {
                'ville_id': ville_id,
                'departement_id': row['departement_id'],
                'nom_commune': row['nom_commune'],
                'v_nom_departement': row['v_nom_departement'],
                'v_slug_departement': row['v_slug_departement'],
                'v_nom_region': row['v_nom_region'],
                'code_commune_INSEE': row['code_commune_INSEE'],
                "latitude": row['latitude'],
                "longitude": row['longitude'],
                'code_postal': row['code_postal'],
                'v_nom_commune_postal': row['v_nom_commune_postal'],
                'v_nbr_habitants': row['v_nbr_habitants'],
                'slug_nom_commune': row['slug_nom_commune'],
                'code_departement': row['code_departement'],
                'v_slug_nom_departement': row['v_slug_nom_departement'],
                'villes_adjacentes': []
            }
        
        if row['id'] is not None:
            ville_adjacente = {
                'id': row['id'],
                'nbr_habitants': row['nbr_habitants'],
                'nom_commune': row['adj_nom_commune'],
                'slug_nom_commune': row['adj_slug_nom_commune'],
                'slug_nom_region': row['slug_nom_region'],
                'nom_region': row['nom_region'],
                'slug_nom_departement': row['slug_nom_departement'],
                'nom_departement': row['nom_departement'],
                'code_commune_INSEE': row['code_commune_INSEE'],
                'code_postal': row['code_postal'],
                'nom_commune_postal': row['nom_commune_postal'],
                'code_departement': row['adj_code_departement'],
                'distance_km': row['adj_distance_km'],
                'road_distance_km': row['adj_road_distance_km']
            }
            villes_dict[ville_id]['villes_adjacentes'].append(ville_adjacente)
    
    return list(villes_dict.values())

def get_departement_by_slug(slug):
    """Récupère un département par son slug"""
    logging.info(f"Récupération du département avec le slug: {slug}")
    with sqlite3.connect("db_villes.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM departements WHERE slug_nom = ?", (slug,))
        departement = cursor.fetchone()
    return dict(departement) if departement else None

def get_ville_by_insee(insee_code):
    """Récupère une ville par son code INSEE"""
    logging.info(f"Récupération de la ville avec le code INSEE: {insee_code}")
    with sqlite3.connect("db_villes.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM villes WHERE code_commune_INSEE = ?", (insee_code,))
        ville = cursor.fetchone()
    return dict(ville) if ville else None

def get_ville_by_id(id):
    """Récupère une ville par son id"""
    # logging.info(f"Récupération de la ville avec l'id: {id}")
    with sqlite3.connect("db_villes.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        sql = """SELECT 
            v_adjacente.id,
            v_adjacente.nbr_habitants,
            v_adjacente.nom_commune,
            v_adjacente.slug_nom_commune,
            v_adjacente.slug_nom_region,
            v_adjacente.nom_region,
            v_adjacente.slug_nom_departement,
            v_adjacente.nom_departement,
            v_adjacente.code_commune_INSEE,
            v_adjacente.code_postal,
            v_adjacente.nom_commune_postal,
            v_adjacente.code_departement,
            v_adjacente.nom_departement
        FROM villes v
        JOIN villes_adjacences va ON v.id = va.ville_id
        JOIN villes v_adjacente ON va.ville_adjacente_id = v_adjacente.id
        WHERE v.id = ?;
        """
        cursor.execute(sql, (id,))
        adjacentes = cursor.fetchall()
    return [dict(ville) for ville in adjacentes] if adjacentes else []

def get_top_villes_from_dept(departement_id, limit=15,min_habitants=0):
    """Récupère la ville ayant le plus d'habitants d'un département donné, sans tenir compte des arrondissements"""
    logging.info(
        f"Récupération des villes avec le plus d'habitants pour le département {departement_id}")
    with sqlite3.connect("db_villes.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT *
            FROM villes
            WHERE departement_id = ? AND nbr_habitants > ?
            AND NOT (
                nom_commune_postal LIKE 'Paris %'
                OR nom_commune_postal LIKE 'Lyon %'
                OR nom_commune_postal LIKE 'Marseille %'
            )
            ORDER BY nbr_habitants DESC
        """, (departement_id,min_habitants))
        villes = cursor.fetchall()

        # garde seulement les villes avec un code_commune_INSEE différent
        arr_villes = []
        arr_code_commune_INSEE = []
        for ville in villes:
            if ville['code_commune_INSEE'] not in arr_code_commune_INSEE:
                data = dict(ville)
                adjacences = get_ville_by_id(data['id'])
                # adjacences = ville['adjacences'].split("|") if ville['adjacences'] else []
                # adjacences = []
                # slug_adjacences = ville['slug_adjacences'].split("|") if ville['slug_adjacences'] else []
                # for sa in slug_adjacences:
                #     v = get_ville_by_id(sa, ville['departement_id'])
                #     if v:
                #         adjacences.append(v)

                # # data['adjacences'] = zip(adjacences, slug_adjacences)
                data['adjacences'] = adjacences
                arr_villes.append(data)
                arr_code_commune_INSEE.append(ville['code_commune_INSEE'])

        result = [dict(ville) for ville in arr_villes] if arr_villes else []
    return result[:limit]

def get_top_villes_from_region(region_id, limit=15):
    """Récupère la ville ayant le plus d'habitants d'une région donnée, sans tenir compte des arrondissements"""
    logging.info(
        f"Récupération des villes avec le plus d'habitants pour la région {region_id}...")
    with sqlite3.connect("db_villes.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT *
            FROM villes
            WHERE region_id = ?
            AND NOT (
                nom_commune_postal LIKE 'Paris %'
                OR nom_commune_postal LIKE 'Lyon %'
                OR nom_commune_postal LIKE 'Marseille %'
            )
            ORDER BY nbr_habitants DESC
        """, (region_id,))
        villes = cursor.fetchall()

        # garde seulement les villes avec un code_commune_INSEE différent
        arr_villes = []
        arr_code_commune_INSEE = []
        for ville in villes:
            if ville['code_commune_INSEE'] not in arr_code_commune_INSEE:
                arr_villes.append(dict(ville))
                arr_code_commune_INSEE.append(ville['code_commune_INSEE'])

        result = [dict(ville) for ville in arr_villes] if arr_villes else []
    return result[:limit]

def get_top_villes_from_france(limit=45):
    """Récupère la ville ayant le plus d'habitants de France, sans tenir compte des arrondissements"""
    logging.info(
        "Récupération des villes avec le plus d'habitants pour la France...")
    with sqlite3.connect("db_villes.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT *
            FROM villes
            WHERE NOT (
                nom_commune_postal LIKE 'Paris %'
                OR nom_commune_postal LIKE 'Lyon %'
                OR nom_commune_postal LIKE 'Marseille %'
            )
            ORDER BY nbr_habitants DESC
                       LIMIT ?
        """, (limit,))
        villes = cursor.fetchall()

        # garde seulement les villes avec un code_commune_INSEE différent
        arr_villes = []
        arr_code_commune_INSEE = []
        for ville in villes:
            if ville['code_commune_INSEE'] not in arr_code_commune_INSEE:
                arr_villes.append(dict(ville))
                arr_code_commune_INSEE.append(ville['code_commune_INSEE'])

        result = [dict(ville) for ville in arr_villes] if arr_villes else []
    return result

def get_data_from_db():
    """Récupère toutes les données de la base avec un seul cursor"""
    logging.info("Connexion à la base de données...")

    with sqlite3.connect("db_villes.db") as conn:
        # Configuration pour accéder aux colonnes par nom
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Récupération des régions
        logging.info("Récupération des régions...")
        cursor.execute("SELECT * FROM regions ORDER BY nom")
        regions = [dict(row) for row in cursor.fetchall()]

        # Récupération des départements avec leurs régions
        logging.info("Récupération des départements...")
        cursor.execute("""
            SELECT d.*, r.nom as nom_region_complet, r.slug_nom as slug_region
            FROM departements d 
            JOIN regions r ON d.region_id = r.id
            ORDER BY d.nom
        """)
        departements = [dict(row) for row in cursor.fetchall()]

        # Récupération des villes (limitée pour éviter la surcharge mémoire)
        logging.info("Récupération des villes...")
        cursor.execute("""
            SELECT 
                v.id,
                v.code_commune_INSEE,
                v.slug_nom_commune as slug_ville,
                v.nom_commune_postal,
                v.code_postal,
                v.nbr_habitants as nb_habitants,
                v.libelle_acheminement,
                v.ligne_5,
                v.latitude,
                v.longitude,
                v.code_commune,
                v.article,
                v.nom_commune,
                v.nom_commune_complet,
                v.code_departement,
                v.departement_id,
                v.nom_departement,
                v.code_region,
                v.region_id,
                v.nom_region,
                v.adjacences,
                v.slug_adjacences,
                d.nom as nom_departement_complet, 
                r.nom as nom_region_complet
            FROM villes v 
            JOIN departements d ON v.departement_id = d.id
            JOIN regions r ON v.region_id = r.id
            WHERE nbr_habitants > 1000 
            ORDER BY v.nom_commune
            
        """)
        villes = [dict(row) for row in cursor.fetchall()]

        # Récupération des entreprises (échantillon)
        logging.info("Récupération des entreprises...")
        cursor.execute("SELECT * FROM businesses LIMIT 100")
        businesses = [dict(row) for row in cursor.fetchall()]

    logging.info(
        f"Données récupérées: {len(regions)} régions, {len(departements)} départements, {len(villes)} villes, {len(businesses)} entreprises")
    return regions, departements, villes, businesses
