import re
import hashlib


def expand_spintax(text):
    """
    Expanse toutes les combinaisons possibles d'un texte spintax.
    
    Args:
        text (str): Le texte contenant des expressions spintax {option1|option2}
        
    Returns:
        list: Liste de toutes les combinaisons possibles
    """
    # Recherche la première occurrence d'un spintax (expression entre accolades sans accolades imbriquées)
    match = re.search(r'\{([^{}]+)\}', text)
    
    if match:
        # Position de départ et longueur de l'expression trouvée
        start = match.start()
        length = len(match.group(0))
        
        # Découpage des alternatives séparées par '|'
        options = match.group(1).split('|')
        result = []
        
        # Pour chaque alternative, on remplace l'expression trouvée par l'alternative et on continue récursivement
        for option in options:
            # Remplacer uniquement la première occurrence de l'expression trouvée
            new_text = text[:start] + option + text[start + length:]
            # Fusionner les résultats issus de l'expansion de la nouvelle chaîne
            result.extend(expand_spintax(new_text))
        
        return result
    
    # Si aucun spintax n'est trouvé, on retourne la chaîne dans une liste
    return [text]


def s(text, seed=0):
    """
    Retourne une variante déterministe de la chaîne spintax en fonction du seed.
    
    Args:
        text (str): La chaîne spintax
        seed (int|str): La valeur seed (peut être un entier ou une chaîne)
        
    Returns:
        str: La chaîne obtenue de manière déterministe
    """
    # On utilise un compteur pour distinguer les occurrences lors de la récursion
    counter = [0]  # Utilisation d'une liste pour permettre la modification par référence
    return expand_spintax_recursive(text, seed, counter)


def expand_spintax_recursive(text, seed, counter):
    """
    Fonction récursive qui choisit à chaque étape une alternative déterministe.
    
    Args:
        text (str): La chaîne spintax à traiter
        seed (int|str): La valeur seed
        counter (list): Un compteur pour varier les choix à chaque appel (passé par référence)
        
    Returns:
        str: La chaîne traitée
    """
    # Recherche de la première occurrence de spintax (expression entre accolades sans accolades imbriquées)
    match = re.search(r'\{([^{}]+)\}', text)
    
    if match:
        start = match.start()  # Position de départ de l'expression spintax
        length = len(match.group(0))  # Longueur de l'expression trouvée
        
        # Découpage des options (séparées par '|')
        options = match.group(1).split('|')
        num_options = len(options)
        
        # Calcul d'un index pseudo-aléatoire déterministe à partir du seed et du compteur
        # On combine le seed et le compteur pour générer un hash unique pour cette occurrence
        hash_input = f"{seed}_{counter[0]}"
        hash_obj = hashlib.md5(hash_input.encode('utf-8'))
        hash_hex = hash_obj.hexdigest()
        
        # On prend les 8 premiers caractères du hash (en hexadécimal), que l'on convertit en entier
        rand_val = int(hash_hex[:8], 16)
        
        # Choix de l'indice dans le tableau des options
        index = rand_val % num_options
        selected = options[index]
        
        # On incrémente le compteur pour que les prochains choix soient différents
        counter[0] += 1
        
        # Remplacement de l'expression spintax par l'option sélectionnée
        new_text = text[:start] + selected + text[start + length:]
        
        # Appel récursif jusqu'à épuisement des spintax
        return expand_spintax_recursive(new_text, seed, counter)
    
    # Si aucun spintax n'est présent, on retourne la chaîne finale
    return text


def spin_text(text, seed=0):
    """
    Alias pour la fonction s() pour plus de clarté.
    
    Args:
        text (str): La chaîne spintax
        seed (int|str): La valeur seed
        
    Returns:
        str: La chaîne obtenue de manière déterministe
    """
    return s(text, seed)


def get_all_variations(text):
    """
    Retourne toutes les variations possibles d'un texte spintax.
    
    Args:
        text (str): La chaîne spintax
        
    Returns:
        list: Liste de toutes les variations possibles
    """
    return expand_spintax(text)


def count_variations(text):
    """
    Compte le nombre total de variations possibles sans les générer.
    
    Args:
        text (str): La chaîne spintax
        
    Returns:
        int: Nombre total de variations possibles
    """
    # Recherche toutes les expressions spintax
    matches = re.findall(r'\{([^{}]+)\}', text)
    
    if not matches:
        return 1
    
    total = 1
    for match in matches:
        options = match.split('|')
        total *= len(options)
    
    return total


# Exemples d'utilisation et tests
if __name__ == "__main__":
    # Exemple d'utilisation
    spintax = "{Le|La} {{chat|chaton}|{chien|chiot}} {est|était} {très|vraiment} {mignon|adorable}."
    seed = 12345
    
    print("=== Test de la fonction spin_text (déterministe) ===")
    result = spin_text(spintax, seed)
    print(f"Résultat déterministe avec le seed {seed}:")
    print(result)
    print()
    
    # # Test avec différents seeds
    # print("=== Test avec différents seeds ===")
    # for test_seed in [1, 2, 3, 12345, "test", "ville_123"]:
    #     result = spin_text(spintax, test_seed)
    #     print(f"Seed {test_seed}: {result}")
    # print()
    
    # # Test de toutes les variations
    # print("=== Test de toutes les variations possibles ===")
    # simple_spintax = "{Le|La} {chat|chien} {est|était} {mignon|adorable}."
    # all_variations = get_all_variations(simple_spintax)
    # print(f"Nombre de variations: {len(all_variations)}")
    # for i, variation in enumerate(all_variations, 1):
    #     print(f"{i:2d}. {variation}")
    # print()
    
    # # Test du comptage
    # print("=== Test du comptage de variations ===")
    # test_texts = [
    #     "{Le|La} {chat|chien}",
    #     "{A|B|C} {1|2} {X|Y|Z}",
    #     spintax
    # ]
    
    # for text in test_texts:
    #     count = count_variations(text)
    #     actual_count = len(get_all_variations(text))
    #     print(f"Texte: {text}")
    #     print(f"Comptage calculé: {count}, Comptage réel: {actual_count}")
    #     print(f"✓ Correct" if count == actual_count else "✗ Erreur")
    #     print()
    
    # # Test de reproductibilité
    # print("=== Test de reproductibilité ===")
    # test_seed = "ville_paris_123"
    # result1 = spin_text(spintax, test_seed)
    # result2 = spin_text(spintax, test_seed)
    # print(f"Résultat 1: {result1}")
    # print(f"Résultat 2: {result2}")
    # print(f"✓ Reproductible" if result1 == result2 else "✗ Non reproductible")
