#!/usr/bin/env python
"""
Utilitaires pour la génération d'URLs canoniques et autres fonctions SEO.
Conversion du fichier utils.php vers Python.
"""

import os
from urllib.parse import urlparse, urlunparse, urljoin
from typing import Optional


def slugify(name: str="") -> str:
    """Convertit une chaîne en slug (minuscule, tirets, sans accents)"""
    if name:
        import unicodedata
        name = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode('ascii')
        name = name.lower().replace(' ', '-')
        return ''.join(c for c in name if c.isalnum() or c == '-')
    return ''

def canonical_url(override: Optional[str] = None, 
                 force_https: bool = True, 
                 trailing_slash: bool = True,
                 request_host: Optional[str] = None,
                 request_uri: Optional[str] = None,
                 is_https_context: bool = False) -> str:
    """
    Génère une URL canonique pour le SEO.
    
    Args:
        override (str, optional): URL à utiliser au lieu de construire depuis la requête
        force_https (bool): Forcer HTTPS même si la requête est HTTP
        trailing_slash (bool): Ajouter un slash final (sauf pour la racine)
        request_host (str, optional): Host de la requête (pour les tests)
        request_uri (str, optional): URI de la requête (pour les tests)
        is_https_context (bool): Indique si le contexte est HTTPS
        
    Returns:
        str: URL canonique normalisée
    """
    if override:
        url = override
    else:
        # Déterminer le schéma
        if force_https or is_https_context:
            scheme = 'https://'
        else:
            scheme = 'http://'
        
        # Construire l'URL depuis les paramètres de requête
        host = request_host or os.environ.get('HTTP_HOST', 'localhost')
        uri = request_uri or os.environ.get('REQUEST_URI', '/')
        
        url = scheme + host + uri
    
    # Enlever l'ancre et la query-string (équivalent de strtok en PHP)
    if '#' in url:
        url = url.split('#')[0]
    if '?' in url:
        url = url.split('?')[0]
    
    # Parse URL pour traitement
    parsed = urlparse(url)
    
    # Forcer HTTPS si demandé
    scheme = parsed.scheme
    if force_https and scheme == 'http':
        scheme = 'https'
    
    # Normaliser le slash final (sauf pour la racine)
    path = parsed.path or '/'
    if trailing_slash:
        # Ajouter le slash final si nécessaire (sauf pour la racine)
        if path != '/' and not path.endswith('/'):
            path += '/'
    else:
        # Supprimer le slash final (sauf pour la racine)
        if path != '/' and path.endswith('/'):
            path = path.rstrip('/')
    
    # Reconstruire l'URL
    url = urlunparse((
        scheme,
        parsed.netloc,
        path,
        '',  # params
        '',  # query (déjà supprimée)
        ''   # fragment (déjà supprimé)
    ))
    
    return url


def is_https(request_scheme: Optional[str] = None, 
            server_port: Optional[str] = None,
            https_header: Optional[str] = None) -> bool:
    """
    Détermine si la requête est en HTTPS.
    
    Args:
        request_scheme (str, optional): Schéma de la requête
        server_port (str, optional): Port du serveur
        https_header (str, optional): Header HTTPS
        
    Returns:
        bool: True si HTTPS, False sinon
    """
    # Vérifier le schéma de la requête
    scheme = request_scheme or os.environ.get('REQUEST_SCHEME', '')
    if scheme.lower() == 'https':
        return True
    
    # Vérifier le port (443 = HTTPS)
    port = server_port or os.environ.get('SERVER_PORT', '')
    if port == '443':
        return True
    
    # Vérifier les headers HTTPS
    https = https_header or os.environ.get('HTTPS', '')
    if https.lower() in ['on', '1', 'true']:
        return True
    
    # Vérifier X-Forwarded-Proto (pour les proxies)
    forwarded_proto = os.environ.get('HTTP_X_FORWARDED_PROTO', '')
    if forwarded_proto.lower() == 'https':
        return True
    
    return False


def normalize_url(url: str, 
                 remove_query: bool = True, 
                 remove_fragment: bool = True,
                 trailing_slash: bool = True) -> str:
    """
    Normalise une URL en supprimant les éléments indésirables.
    
    Args:
        url (str): URL à normaliser
        remove_query (bool): Supprimer la query string
        remove_fragment (bool): Supprimer le fragment (#)
        trailing_slash (bool): Ajouter un slash final
        
    Returns:
        str: URL normalisée
    """
    parsed = urlparse(url)
    
    # Construire les composants
    scheme = parsed.scheme
    netloc = parsed.netloc
    path = parsed.path or '/'
    params = parsed.params
    query = '' if remove_query else parsed.query
    fragment = '' if remove_fragment else parsed.fragment
    
    # Normaliser le path
    if trailing_slash and path != '/' and not path.endswith('/'):
        path += '/'
    
    return urlunparse((scheme, netloc, path, params, query, fragment))


def build_canonical_url_for_city(ville_data: dict, 
                                base_url: str = "https://example.com",
                                trailing_slash: bool = True) -> str:
    """
    Construit une URL canonique pour une page de ville.
    
    Args:
        ville_data (dict): Données de la ville
        base_url (str): URL de base du site
        trailing_slash (bool): Ajouter un slash final
        
    Returns:
        str: URL canonique pour la ville
    """
    slug = ville_data.get('slug_ville', ville_data.get('slug_nom_commune', 'ville'))
    url = urljoin(base_url, f"/{slug}.html")
    
    return canonical_url(override=url, trailing_slash=trailing_slash)


def build_canonical_url_for_region(region_data: dict,
                                  base_url: str = "https://example.com",
                                  trailing_slash: bool = True) -> str:
    """
    Construit une URL canonique pour une page de région.
    
    Args:
        region_data (dict): Données de la région
        base_url (str): URL de base du site
        trailing_slash (bool): Ajouter un slash final
        
    Returns:
        str: URL canonique pour la région
    """
    slug = region_data.get('slug_nom', region_data.get('slug_region', 'region'))
    url = urljoin(base_url, f"/region/{slug}.html")
    
    return canonical_url(override=url, trailing_slash=trailing_slash)


def generate_meta_data(title: str,
                      description: str,
                      canonical_url: str,
                      author: str = "Guide Géographique France",
                      site_name: str = "Guide Géographique France",
                      og_image: str = "/images/logo.png") -> dict:
    """
    Génère les métadonnées pour une page.
    
    Args:
        title (str): Titre de la page
        description (str): Description de la page
        canonical_url (str): URL canonique
        author (str): Auteur du contenu
        site_name (str): Nom du site
        og_image (str): Image Open Graph
        
    Returns:
        dict: Métadonnées structurées
    """
    return {
        'title': title,
        'description': description,
        'author': author,
        'siteName': site_name,
        'siteUrl': canonical_url,
        'canonical': canonical_url,
        'ogImage': og_image,
        'twitterImage': og_image,
        'current_url': canonical_url,
        'current_year': '2025'
    }



def get_canonical_url(html_file):
    """Génère l'URL canonique à partir du nom du fichier HTML"""
    base_url = "https://monsite.com/"
    filename = os.path.basename(html_file)
    canonical_url = os.path.join(base_url, filename)
    return canonical_url



# Tests et exemples d'utilisation
if __name__ == "__main__":
    s = slugify('Aix-en-Provence')
    print(s)
    s = slugify('Séron')
    print(s)
    s = slugify('Gondrecourt-le-Château')
    print(s)
    # print("=== Tests des fonctions utilitaires ===\n")
    
    # # Test de canonical_url
    # print("🔗 Test de canonical_url :")
    
    # test_cases = [
    #     {
    #         'override': 'https://example.com/page?param=1#section',
    #         'expected': 'https://example.com/page/'
    #     },
    #     {
    #         'override': 'http://example.com/page',
    #         'force_https': True,
    #         'expected': 'https://example.com/page/'
    #     },
    #     {
    #         'override': 'https://example.com/',
    #         'trailing_slash': True,
    #         'expected': 'https://example.com/'
    #     },
    #     {
    #         'override': 'https://example.com/page/',
    #         'trailing_slash': False,
    #         'expected': 'https://example.com/page'
    #     }
    # ]
    
    # for i, test in enumerate(test_cases, 1):
    #     override = test.get('override')
    #     force_https = test.get('force_https', True)
    #     trailing_slash = test.get('trailing_slash', True)
    #     expected = test['expected']
        
    #     result = canonical_url(
    #         override=override,
    #         force_https=force_https,
    #         trailing_slash=trailing_slash
    #     )
        
    #     status = "✓" if result == expected else "✗"
    #     print(f"  {i}. {status} {override} → {result}")
    #     if result != expected:
    #         print(f"     Attendu: {expected}")
    
    # print("\n🌍 Test pour les villes :")
    
    # # Test avec des données de ville
    # ville_test = {
    #     'slug_ville': 'aix-en-provence',
    #     'nom_commune_complet': 'Aix-en-Provence',
    #     'code_postal': '13100'
    # }
    
    # canonical_ville = build_canonical_url_for_city(ville_test, "https://monsite.com")
    # print(f"URL ville: {canonical_ville}")
    
    # # Test avec des données de région
    # region_test = {
    #     'slug_nom': 'provence-alpes-cote-dazur',
    #     'nom_region': 'Provence-Alpes-Côte d\'Azur'
    # }
    
    # canonical_region = build_canonical_url_for_region(region_test, "https://monsite.com")
    # print(f"URL région: {canonical_region}")
    
    # print("\n📋 Test de génération de métadonnées :")
    
    # meta_data = generate_meta_data(
    #     title="Aix-en-Provence (13100) - Guide complet",
    #     description="Découvrez Aix-en-Provence, belle commune des Bouches-du-Rhône...",
    #     canonical_url=canonical_ville
    # )
    
    # print("Métadonnées générées:")
    # for key, value in meta_data.items():
    #     print(f"  {key}: {value}")
    
    # print("\n🔒 Test de détection HTTPS :")
    
    # # Simulation de différents contextes
    # contexts = [
    #     {'request_scheme': 'https', 'expected': True},
    #     {'server_port': '443', 'expected': True},
    #     {'https_header': 'on', 'expected': True},
    #     {'request_scheme': 'http', 'server_port': '80', 'expected': False}
    # ]
    
    # for context in contexts:
    #     result = is_https(
    #         request_scheme=context.get('request_scheme'),
    #         server_port=context.get('server_port'),
    #         https_header=context.get('https_header')
    #     )
    #     expected = context['expected']
    #     status = "✓" if result == expected else "✗"
    #     print(f"  {status} {context} → HTTPS: {result}")
