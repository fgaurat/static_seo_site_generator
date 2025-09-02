# Template Générique de Contenu

Ce template `content.html` est une version générique et flexible du template spécialisé monte-escalier. Il peut être utilisé pour créer différents types de pages de contenu comme :

- Pages "Qui sommes-nous"
- Mentions légales
- Politique de confidentialité
- Pages de services
- Pages d'information générale

## Fonctionnalités

### ✅ Optimisations SEO
- Meta tags complets (title, description, canonical)
- Open Graph et Twitter Cards
- Support JSON-LD Schema.org
- Structure HTML sémantique

### ✅ Design Responsive
- Framework Tailwind CSS intégré
- Design adaptatif mobile/desktop
- Composants modernes et accessibles

### ✅ Sections Modulaires
- Header personnalisable
- Fil d'Ariane optionnel
- Hero section optionnelle
- Section de contenu principal
- Section supplémentaire optionnelle
- Footer configurable

### ✅ Styles Markdown
- Styles complets pour le contenu markdown
- Typographie optimisée
- Support des tableaux, listes, citations
- Code syntax highlighting

## Variables du Template

### Variables Obligatoires

```python
{
    'title': 'Titre de la page',
    'content': 'Contenu HTML de la page',
    'canonical': 'https://monsite.com/ma-page'
}
```

### Variables Optionnelles

#### Informations du Site
```python
{
    'site_name': 'Nom du site',
    'tagline': 'Slogan du site',
    'description': 'Description meta de la page',
    'og_image': 'URL de l\'image Open Graph',
    'schema_json': 'JSON-LD Schema.org'
}
```

#### Header
```python
{
    'logo_icon': '<svg>...</svg>',  # Icône SVG personnalisée
    'cta_button': {
        'text': 'Texte du bouton',
        'url': '/lien'
    }
}
```

#### Fil d'Ariane
```python
{
    'breadcrumbs': [
        {'name': 'Accueil', 'url': '/'},
        {'name': 'Page actuelle', 'url': None}
    ]
}
```

#### Hero Section
```python
{
    'show_hero': True,
    'subtitle': 'Sous-titre de la hero section',
    'hero_background': {
        'type': 'image',  # ou 'video'
        'url': '/path/to/background.jpg',
        'alt': 'Description de l\'image'
    },
    'hero_cta': [
        {
            'text': 'Bouton principal',
            'url': '/action',
            'class': 'bg-orange-500 hover:bg-orange-600 text-white px-8 py-4 rounded-lg font-bold text-lg transition-colors'
        }
    ]
}
```

#### Call-to-Action dans le Contenu
```python
{
    'content_cta': {
        'title': 'Titre du CTA',
        'description': 'Description optionnelle',
        'text': 'Texte du bouton',
        'url': '/action',
        'class': 'classes CSS personnalisées'
    }
}
```

#### Section Supplémentaire
```python
{
    'additional_section': {
        'title': 'Titre de la section',
        'description': 'Description optionnelle',
        'content': 'Contenu HTML libre',
        'items': [
            {
                'icon': '<svg>...</svg>',
                'title': 'Titre de l\'item',
                'description': 'Description de l\'item',
                'link': {
                    'text': 'En savoir plus',
                    'url': '/lien'
                }
            }
        ]
    }
}
```

#### Footer
```python
{
    'footer_description': 'Description de l\'entreprise',
    'footer_info': [
        'Information 1',
        'Information 2'
    ],
    'footer_links': {
        'title': 'Liens utiles',
        'items': [
            {'text': 'Lien 1', 'url': '/lien1'},
            {'text': 'Lien 2', 'url': '/lien2'}
        ]
    },
    'contact_info': {
        'title': 'Contact',
        'items': [
            {'icon': '📞', 'text': '01 23 45 67 89'},
            {'icon': '📧', 'text': 'contact@site.com'}
        ]
    },
    'legal_links': [
        {'text': 'Mentions légales', 'url': '/mentions-legales'},
        {'text': 'Politique de confidentialité', 'url': '/politique-confidentialite'}
    ],
    'current_year': '2024',
    'copyright_text': 'Tous droits réservés'
}
```

## Exemples d'Utilisation

### Page Simple (Mentions Légales)
```python
context = {
    'title': 'Mentions légales',
    'site_name': 'MonSite',
    'description': 'Mentions légales du site MonSite',
    'canonical': 'https://monsite.com/mentions-legales',
    'content': '''
        <h2>Éditeur du site</h2>
        <p>Informations légales...</p>
    ''',
    'breadcrumbs': [
        {'name': 'Accueil', 'url': '/'},
        {'name': 'Mentions légales', 'url': None}
    ]
}
```

### Page avec Hero Section
```python
context = {
    'title': 'Nos Services',
    'site_name': 'MonEntreprise',
    'show_hero': True,
    'subtitle': 'Des solutions sur mesure',
    'hero_cta': [
        {
            'text': 'Demander un devis',
            'url': '/devis'
        }
    ],
    'content': '''
        <h2>Nos Services</h2>
        <p>Description des services...</p>
    ''',
    'additional_section': {
        'title': 'Nos Avantages',
        'items': [
            {
                'title': 'Expertise',
                'description': '10 ans d\'expérience'
            }
        ]
    }
}
```

## Utilisation avec Jinja2

```python
from jinja2 import Environment, FileSystemLoader

# Configuration
env = Environment(loader=FileSystemLoader('templates'))
template = env.get_template('content.html')

# Rendu
html_output = template.render(**context)

# Sauvegarde
with open('ma-page.html', 'w', encoding='utf-8') as f:
    f.write(html_output)
```

## Personnalisation CSS

Le template utilise Tailwind CSS avec des styles personnalisés pour le contenu markdown. Vous pouvez :

1. Modifier les styles dans la section `<style>` du template
2. Ajouter des classes CSS personnalisées via les variables `class`
3. Surcharger les styles avec votre propre feuille de style

## Bonnes Pratiques

### SEO
- Toujours renseigner `title`, `description` et `canonical`
- Utiliser des titres hiérarchiques (H1, H2, H3...)
- Ajouter du JSON-LD Schema.org quand approprié

### Accessibilité
- Utiliser des textes alternatifs pour les images
- Respecter la hiérarchie des titres
- Tester la navigation au clavier

### Performance
- Optimiser les images (WebP, tailles appropriées)
- Minimiser le HTML généré
- Utiliser la mise en cache côté serveur

## Migration depuis le Template Monte-Escalier

Pour migrer une page du template monte-escalier vers ce template générique :

1. Supprimer les sections spécifiques (entreprises locales, vidéo, etc.)
2. Adapter les variables de contexte
3. Simplifier le contenu pour le rendre générique
4. Tester le rendu et ajuster si nécessaire

Voir `content_examples.py` pour des exemples complets d'utilisation.
