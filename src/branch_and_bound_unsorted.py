"""
Branch-and-Bound sans tri préalable
Version corrigée - bug fix dans le calcul des bornes
"""

import time
from greedy_algorithms import greedy_fractional, greedy_integer, sort_by_ratio


class Node:
    """
    Classe représentant un noeud dans l'arbre Branch-and-Bound.
    """
    def __init__(self, level, current_value, current_weight, solution):
        self.level = level
        self.current_value = current_value
        self.current_weight = current_weight
        self.solution = solution.copy()
        self.upper_bound = 0


def find_sorted_position(item_index, sorted_indices):
    """
    Trouve la position d'un article dans la liste triée.
    """
    for pos, idx in enumerate(sorted_indices):
        if idx == item_index:
            return pos
    return len(sorted_indices)


def branch_and_bound_no_sort(W, n, weights, values, verbose=False):
    """
    Version de Branch-and-Bound sans tri préalable.
    Branchement dans l'ordre original, bornes calculées avec indices triés.
    VERSION CORRIGÉE - bug fix dans le calcul de start_from
    """
    start_time = time.perf_counter()
    
    if verbose:
        print(f"\n{'='*70}")
        print("DÉMARRAGE BRANCH-AND-BOUND SANS TRI (VERSION CORRIGÉE)")
        print(f"{'='*70}")
        print(f"Capacité W = {W} kg")
        print(f"Nombre d'articles n = {n}")
    
    # Indices pour le branchement (ordre original)
    branch_indices = list(range(n))
    
    # Indices triés pour le calcul des bornes
    sorted_indices = sort_by_ratio(n, weights, values)
    
    # Initialisation avec l'heuristique gloutonne (ordre original)
    best_value_from_branching, best_weight, best_solution = greedy_integer(
        W, n, weights, values, branch_indices, verbose
    )
    
    # Aussi calculer avec l'ordre trié pour avoir une meilleure borne
    best_value_from_sorted, _, sorted_solution = greedy_integer(
        W, n, weights, values, sorted_indices, False
    )
    
    # Prendre la meilleure valeur
    best_value = max(best_value_from_branching, best_value_from_sorted)
    if best_value_from_sorted > best_value_from_branching:
        best_weight = sum(weights[i] for i in range(n) if sorted_solution[i] == 1)
        best_solution = sorted_solution
    
    if verbose:
        print(f"\nBorne inférieure initiale (heuristique gloutonne): {best_value}")
        print(f"  - Avec ordre original: {best_value_from_branching}")
        print(f"  - Avec ordre trié: {best_value_from_sorted}")
        print(f"Poids utilisé: {best_weight} kg")
    
    # Statistiques
    nodes_explored = 0
    nodes_pruned = 0
    
    # Noeud racine
    initial_solution = [-1] * n
    
    root = Node(0, 0, 0, initial_solution)
    root.upper_bound = greedy_fractional(
        W, n, weights, values, sorted_indices, 0, 0, 0
    )
    
    if verbose:
        print(f"Borne supérieure initiale (relaxation fractionnaire): {root.upper_bound:.2f}")
        print(f"\n{'='*70}")
        print("EXPLORATION DE L'ARBRE")
        print(f"{'='*70}")
    
    # Pile pour l'exploration DFS
    stack = [root]
    
    while stack:
        current_node = stack.pop()
        nodes_explored += 1
        
        if verbose and nodes_explored <= 50:  # Augmenté pour voir plus de nœuds
            print(f"\nNœud #{nodes_explored} - Niveau {current_node.level}")
            print(f"  Valeur actuelle: {current_node.current_value}, Poids: {current_node.current_weight}")
            print(f"  Borne supérieure: {current_node.upper_bound:.2f}")
        
        # Élagage strict - pruner seulement si UB <= LB
        if current_node.upper_bound <= best_value:
            nodes_pruned += 1
            if verbose and nodes_explored <= 50:
                print(f"  → ÉLAGUÉ (borne insuffisante: {current_node.upper_bound:.2f} ≤ {best_value})")
            continue
        
        # Si on a exploré tous les articles
        if current_node.level >= n:
            if current_node.current_value > best_value:
                best_value = current_node.current_value
                best_weight = current_node.current_weight
                best_solution = current_node.solution.copy()
                if verbose:
                    print(f"  → Nouvelle meilleure solution! Valeur: {best_value}")
            continue
        
        # Article à considérer (ordre original)
        item_index = branch_indices[current_node.level]
        
        # Trouver la position dans la liste triée
        sorted_pos = find_sorted_position(item_index, sorted_indices)
        
        if verbose and nodes_explored <= 50:
            ratio = values[item_index] / weights[item_index] if weights[item_index] > 0 else 0
            print(f"  Article considéré: #{item_index} (poids={weights[item_index]}, valeur={values[item_index]}, ratio={ratio:.2f})")
            print(f"  Position dans liste triée: {sorted_pos}")
        
        # CORRECTION IMPORTANTE: Pour la borne, on doit considérer les articles 
        # qui viennent APRÈS dans la liste triée, mais seulement ceux qui n'ont pas encore été fixés
        # start_from = prochaine position dans sorted_indices après sorted_pos
        # Mais il faut exclure les articles déjà traités
        
        # Déterminer quels articles ont déjà été fixés
        fixed_items = set()
        for i in range(current_node.level):
            fixed_items.add(branch_indices[i])
        
        # Trouver la prochaine position dans sorted_indices qui n'a pas été fixée
        start_from = 0
        for pos in range(len(sorted_indices)):
            if sorted_indices[pos] not in fixed_items:
                start_from = pos
                break
        
        # Branche droite: ne pas prendre l'article
        right_solution = current_node.solution.copy()
        right_solution[item_index] = 0
        
        right_node = Node(
            current_node.level + 1,
            current_node.current_value,
            current_node.current_weight,
            right_solution
        )
        
        right_node.upper_bound = greedy_fractional(
            W, n, weights, values,
            sorted_indices,
            right_node.current_weight,
            right_node.current_value,
            start_from
        )
        
        if right_node.upper_bound > best_value:
            stack.append(right_node)
            if verbose and nodes_explored <= 50:
                print(f"    Branche droite (NE PAS prendre): ajoutée à la pile (UB={right_node.upper_bound:.2f})")
        else:
            nodes_pruned += 1
            if verbose and nodes_explored <= 50:
                print(f"    Branche droite (NE PAS prendre): ÉLAGUÉE (UB={right_node.upper_bound:.2f} ≤ LB={best_value})")
        
        # Branche gauche: prendre l'article (si faisable)
        if current_node.current_weight + weights[item_index] <= W:
            left_solution = current_node.solution.copy()
            left_solution[item_index] = 1
            
            left_node = Node(
                current_node.level + 1,
                current_node.current_value + values[item_index],
                current_node.current_weight + weights[item_index],
                left_solution
            )
            
            # Mettre à jour start_from pour exclure l'article qu'on vient de prendre
            # Il faut trouver la prochaine position après avoir pris cet article
            new_fixed_items = fixed_items.copy()
            new_fixed_items.add(item_index)
            
            new_start_from = 0
            for pos in range(len(sorted_indices)):
                if sorted_indices[pos] not in new_fixed_items:
                    new_start_from = pos
                    break
            
            left_node.upper_bound = greedy_fractional(
                W, n, weights, values,
                sorted_indices,
                left_node.current_weight,
                left_node.current_value,
                new_start_from
            )
            
            # Vérifier si on a une nouvelle meilleure solution
            if left_node.current_value > best_value:
                best_value = left_node.current_value
                best_weight = left_node.current_weight
                best_solution = left_solution.copy()
                if verbose and nodes_explored <= 50:
                    print(f"    Branche gauche (PRENDRE): → Nouvelle meilleure solution! Valeur: {best_value}")
            
            if left_node.upper_bound > best_value:
                stack.append(left_node)
                if verbose and nodes_explored <= 50:
                    print(f"    Branche gauche (PRENDRE): ajoutée à la pile (UB={left_node.upper_bound:.2f})")
            else:
                nodes_pruned += 1
                if verbose and nodes_explored <= 50:
                    print(f"    Branche gauche (PRENDRE): ÉLAGUÉE (UB={left_node.upper_bound:.2f} ≤ LB={best_value})")
        else:
            nodes_pruned += 1
            if verbose and nodes_explored <= 50:
                print(f"    Branche gauche (PRENDRE): INFAISABLE (dépasse capacité)")
    
    end_time = time.perf_counter()
    computation_time = end_time - start_time
    
    # Préparer les résultats
    selected_items = []
    selected_items_details = []
    for i in range(n):
        if best_solution[i] == 1:
            selected_items.append(i)
            selected_items_details.append({
                'index': i,
                'weight': weights[i],
                'value': values[i],
                'ratio': values[i] / weights[i] if weights[i] > 0 else 0
            })
    
    if verbose:
        print(f"\n{'='*70}")
        print("RÉSULTAT FINAL")
        print(f"{'='*70}")
        print(f"Valeur optimale: {best_value}")
        print(f"Poids total utilisé: {best_weight} / {W} kg")
        print(f"\nArticles sélectionnés ({len(selected_items)}):")
        for item in selected_items_details:
            print(f"  - Article #{item['index']}: poids={item['weight']} kg, valeur={item['value']}, ratio={item['ratio']:.2f}")
        print(f"\nStatistiques:")
        print(f"  - Nœuds explorés: {nodes_explored}")
        print(f"  - Nœuds élagués: {nodes_pruned}")
        print(f"  - Temps de calcul: {computation_time:.10f} secondes")
    
    results = {
        'optimal_value': best_value,
        'total_weight': best_weight,
        'selected_items': selected_items,
        'selected_items_details': selected_items_details,
        'solution': best_solution,
        'computation_time': computation_time,
        'nodes_explored': nodes_explored,
        'nodes_pruned': nodes_pruned
    }
    
    return results