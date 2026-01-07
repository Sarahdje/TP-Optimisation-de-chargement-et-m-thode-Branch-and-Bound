"""
Module contenant les algorithmes gloutons pour le problème du sac-à-dos
Version corrigée avec gestion améliorée des bornes
"""

def sort_by_ratio(n, weights, values):
    """
    Trie les articles par ratio valeur/poids décroissant.
    
    Args:
        n (int): Nombre d'articles
        weights (list): Liste des poids
        values (list): Liste des valeurs
        
    Returns:
        list: Liste d'indices triés par ratio décroissant
    """
    items = []
    for i in range(n):
        if weights[i] > 0:
            ratio = values[i] / weights[i]
        else:
            ratio = float('inf')
        items.append((i, ratio))
    
    # Tri par ratio décroissant, avec index comme tie-breaker pour stabilité
    items.sort(key=lambda x: (-x[1], x[0]))
    
    sorted_indices = [item[0] for item in items]
    
    return sorted_indices


def greedy_fractional(W, n, weights, values, sorted_indices, current_weight=0, current_value=0, start_level=0):
    """
    Algorithme glouton fractionnaire pour calculer la borne supérieure.
    
    Args:
        W (int): Capacité totale
        n (int): Nombre d'articles
        weights (list): Liste des poids
        values (list): Liste des valeurs
        sorted_indices (list): Indices triés par ratio décroissant
        current_weight (int): Poids déjà utilisé
        current_value (float): Valeur déjà obtenue
        start_level (int): À partir de quel niveau dans sorted_indices considérer
        
    Returns:
        float: Borne supérieure (valeur maximale possible)
    """
    remaining_capacity = W - current_weight
    upper_bound = float(current_value)
    
    # IMPORTANT: Considérer uniquement les articles à partir de start_level
    for k in range(start_level, n):
        i = sorted_indices[k]
        
        if weights[i] <= remaining_capacity:
            # Prendre l'article entier
            upper_bound += values[i]
            remaining_capacity -= weights[i]
        else:
            # Prendre une fraction de l'article
            if weights[i] > 0:
                fraction = remaining_capacity / weights[i]
                upper_bound += fraction * values[i]
            break
    
    return upper_bound


def greedy_integer(W, n, weights, values, indices, verbose=False):
    """
    Algorithme glouton entier pour obtenir une solution réalisable (borne inférieure).
    
    Args:
        W (int): Capacité totale
        n (int): Nombre d'articles
        weights (list): Liste des poids
        values (list): Liste des valeurs
        indices (list): Ordre dans lequel considérer les articles
        verbose (bool): Afficher les détails
        
    Returns:
        tuple: (valeur_totale, poids_total, solution)
            - valeur_totale: valeur de la solution
            - poids_total: poids de la solution
            - solution: liste binaire indiquant les articles sélectionnés
    """
    if verbose:
        print(f"\n{'='*70}")
        print("ALGORITHME GLOUTON ENTIER (Heuristique initiale)")
        print(f"{'='*70}")
    
    solution = [0] * n
    total_weight = 0
    total_value = 0
    
    if verbose:
        print(f"\nCapacité disponible: {W} kg")
        print("\nItérations:")
    
    for k in range(n):
        i = indices[k]
        
        if total_weight + weights[i] <= W:
            solution[i] = 1
            total_weight += weights[i]
            total_value += values[i]
            
            if verbose:
                ratio = values[i] / weights[i] if weights[i] > 0 else 0
                print(f"  Iter {k+1}: Prendre article #{i} (poids={weights[i]}, valeur={values[i]}, ratio={ratio:.2f})")
                print(f"           → Poids total: {total_weight}/{W} kg, Valeur: {total_value}")
        else:
            if verbose:
                print(f"  Iter {k+1}: Ignorer article #{i} (poids={weights[i]} - ne rentre pas)")
    
    if verbose:
        print(f"\n{'='*70}")
        print(f"Solution gloutonne finale:")
        print(f"  - Valeur totale: {total_value}")
        print(f"  - Poids total: {total_weight}/{W} kg")
        print(f"  - Taux de remplissage: {(total_weight/W)*100:.1f}%")
        print(f"{'='*70}")
    
    return total_value, total_weight, solution