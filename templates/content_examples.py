"""
Exemples d'utilisation du template content.html générique
Ce fichier montre comment utiliser le template pour différents types de pages
"""

# Exemple pour une page "Qui sommes-nous"
qui_sommes_nous_context = {
    'title': 'Qui sommes-nous',
    'site_name': 'MonEntreprise',
    'tagline': 'Excellence et innovation depuis 2010',
    'description': 'Découvrez l\'histoire et les valeurs de MonEntreprise, leader dans son domaine depuis plus de 10 ans.',
    'canonical': 'https://monsite.com/qui-sommes-nous',
    'content': '''
        <h2>Notre Histoire</h2>
        <p>Fondée en 2010, MonEntreprise s'est rapidement imposée comme un acteur majeur de son secteur...</p>
        
        <h2>Nos Valeurs</h2>
        <ul>
            <li><strong>Excellence</strong> : Nous visons l'excellence dans tous nos projets</li>
            <li><strong>Innovation</strong> : Nous restons à la pointe de la technologie</li>
            <li><strong>Proximité</strong> : Nous privilégions le contact humain</li>
        </ul>
        
        <h2>Notre Équipe</h2>
        <p>Notre équipe de professionnels expérimentés met son savoir-faire à votre service...</p>
    ''',
    'breadcrumbs': [
        {'name': 'Accueil', 'url': '/'},
        {'name': 'Qui sommes-nous', 'url': None}
    ],
    'content_cta': {
        'title': 'Prêt à travailler avec nous ?',
        'description': 'Contactez-nous pour discuter de votre projet',
        'text': 'Nous contacter',
        'url': '/contact'
    },
    'footer_description': 'MonEntreprise, votre partenaire de confiance depuis 2010.',
    'footer_links': {
        'title': 'Liens utiles',
        'items': [
            {'text': 'Nos services', 'url': '/services'},
            {'text': 'Réalisations', 'url': '/realisations'},
            {'text': 'Blog', 'url': '/blog'},
            {'text': 'Contact', 'url': '/contact'}
        ]
    },
    'contact_info': {
        'title': 'Contact',
        'items': [
            {'icon': '📞', 'text': '01 23 45 67 89'},
            {'icon': '📧', 'text': 'contact@monentreprise.com'},
            {'icon': '📍', 'text': '123 Rue de la Paix, 75001 Paris'}
        ]
    },
    'legal_links': [
        {'text': 'Mentions légales', 'url': '/mentions-legales'},
        {'text': 'Politique de confidentialité', 'url': '/politique-confidentialite'}
    ]
}

# Exemple pour une page "Mentions légales"
mentions_legales_context = {
    'title': 'Mentions légales',
    'site_name': 'MonEntreprise',
    'description': 'Mentions légales du site MonEntreprise - Informations légales obligatoires.',
    'canonical': 'https://monsite.com/mentions-legales',
    'content': '''
        <h2>Éditeur du site</h2>
        <p><strong>Raison sociale :</strong> MonEntreprise SARL<br>
        <strong>Adresse :</strong> 123 Rue de la Paix, 75001 Paris<br>
        <strong>Téléphone :</strong> 01 23 45 67 89<br>
        <strong>Email :</strong> contact@monentreprise.com</p>
        
        <h2>Hébergement</h2>
        <p><strong>Hébergeur :</strong> OVH SAS<br>
        <strong>Adresse :</strong> 2 rue Kellermann, 59100 Roubaix</p>
        
        <h2>Propriété intellectuelle</h2>
        <p>L'ensemble de ce site relève de la législation française et internationale sur le droit d'auteur et la propriété intellectuelle...</p>
        
        <h2>Données personnelles</h2>
        <p>Conformément à la loi "Informatique et Libertés" du 6 janvier 1978 modifiée et au RGPD...</p>
    ''',
    'breadcrumbs': [
        {'name': 'Accueil', 'url': '/'},
        {'name': 'Mentions légales', 'url': None}
    ],
    'footer_description': 'MonEntreprise, votre partenaire de confiance depuis 2010.',
    'legal_links': [
        {'text': 'Politique de confidentialité', 'url': '/politique-confidentialite'}
    ]
}

# Exemple pour une page "Politique de confidentialité"
politique_confidentialite_context = {
    'title': 'Politique de confidentialité',
    'site_name': 'MonEntreprise',
    'description': 'Politique de confidentialité de MonEntreprise - Protection de vos données personnelles.',
    'canonical': 'https://monsite.com/politique-confidentialite',
    'content': '''
        <h2>Collecte des données</h2>
        <p>Nous collectons les données personnelles suivantes :</p>
        <ul>
            <li>Nom et prénom</li>
            <li>Adresse email</li>
            <li>Numéro de téléphone</li>
            <li>Adresse postale</li>
        </ul>
        
        <h2>Utilisation des données</h2>
        <p>Vos données personnelles sont utilisées pour :</p>
        <ul>
            <li>Traiter vos demandes</li>
            <li>Vous envoyer des informations commerciales</li>
            <li>Améliorer nos services</li>
        </ul>
        
        <h2>Vos droits</h2>
        <p>Conformément au RGPD, vous disposez des droits suivants :</p>
        <ul>
            <li>Droit d'accès à vos données</li>
            <li>Droit de rectification</li>
            <li>Droit à l'effacement</li>
            <li>Droit à la portabilité</li>
        </ul>
        
        <h2>Contact</h2>
        <p>Pour exercer vos droits, contactez-nous à : <a href="mailto:dpo@monentreprise.com">dpo@monentreprise.com</a></p>
    ''',
    'breadcrumbs': [
        {'name': 'Accueil', 'url': '/'},
        {'name': 'Politique de confidentialité', 'url': None}
    ],
    'footer_description': 'MonEntreprise, votre partenaire de confiance depuis 2010.',
    'legal_links': [
        {'text': 'Mentions légales', 'url': '/mentions-legales'}
    ]
}

# Exemple pour une page avec hero section
page_avec_hero_context = {
    'title': 'Nos Services',
    'site_name': 'MonEntreprise',
    'tagline': 'Excellence et innovation',
    'description': 'Découvrez tous nos services professionnels adaptés à vos besoins.',
    'canonical': 'https://monsite.com/services',
    'show_hero': True,
    'subtitle': 'Des solutions sur mesure pour votre réussite',
    'hero_cta': [
        {
            'text': '🎯 Demander un devis',
            'url': '/devis',
            'class': 'bg-orange-500 hover:bg-orange-600 text-white px-8 py-4 rounded-lg font-bold text-lg transition-colors'
        },
        {
            'text': '📞 Nous appeler',
            'url': 'tel:0123456789',
            'class': 'bg-white text-blue-600 hover:bg-gray-100 px-8 py-4 rounded-lg font-bold text-lg transition-colors'
        }
    ],
    'content': '''
        <h2>Nos Domaines d'Expertise</h2>
        <p>Nous intervenons dans plusieurs domaines pour répondre à tous vos besoins...</p>
        
        <h3>Conseil et Stratégie</h3>
        <p>Notre équipe d'experts vous accompagne dans la définition de votre stratégie...</p>
        
        <h3>Développement</h3>
        <p>Nous développons des solutions techniques innovantes et performantes...</p>
        
        <h3>Support et Maintenance</h3>
        <p>Un service de support réactif et une maintenance préventive...</p>
    ''',
    'additional_section': {
        'title': 'Pourquoi nous choisir ?',
        'description': 'Découvrez les avantages de travailler avec MonEntreprise',
        'items': [
            {
                'icon': '<svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>',
                'title': 'Expertise Reconnue',
                'description': 'Plus de 10 ans d\'expérience dans le domaine'
            },
            {
                'icon': '<svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>',
                'title': 'Réactivité',
                'description': 'Réponse sous 24h et intervention rapide'
            },
            {
                'icon': '<svg class="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 100 4m0-4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 100 4m0-4v2m0-6V4"></path></svg>',
                'title': 'Solutions Sur Mesure',
                'description': 'Chaque projet est unique, nos solutions aussi'
            }
        ]
    },
    'breadcrumbs': [
        {'name': 'Accueil', 'url': '/'},
        {'name': 'Services', 'url': None}
    ]
}

# Exemple d'utilisation avec Jinja2
def render_page_example():
    """
    Exemple de rendu d'une page avec Jinja2
    """
    import os
    from jinja2 import Environment, FileSystemLoader
    
    # Déterminer le répertoire de base
    current_dir = os.path.dirname(os.path.abspath(__file__))
    templates_dir = os.path.dirname(current_dir) if os.path.basename(current_dir) == 'templates' else current_dir
    
    # Configuration de l'environnement Jinja2
    env = Environment(loader=FileSystemLoader(templates_dir))
    template = env.get_template('templates/content.html')
    
    # Rendu de la page "Qui sommes-nous"
    html_output = template.render(**qui_sommes_nous_context)
    
    # Sauvegarde du fichier HTML dans le répertoire parent
    output_path = os.path.join(templates_dir, 'qui-sommes-nous.html')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_output)
    
    print(f"Page 'Qui sommes-nous' générée avec succès dans : {output_path}")

if __name__ == "__main__":
    render_page_example()
