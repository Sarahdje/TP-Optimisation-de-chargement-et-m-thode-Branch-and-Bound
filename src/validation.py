"""
Module de validation des résultats avec OR-Tools
"""

from ortools.algorithms.python import knapsack_solver


def solve_with_ortools(W, n, weights, values):
    """
    Résout le problème du sac-à-dos avec OR-Tools pour validation.
    
    Args:
        W (int): Capacité du conteneur
        n (int): Nombre d'articles
        weights (list): Liste des poids
        values (list): Liste des valeurs
        
    Returns:
        dict: Résultats de OR-Tools (valeur optimale, solution, temps)
    """
    import time
    
    # Créer le solveur OR-Tools pour le sac-à-dos
    solver = knapsack_solver.KnapsackSolver(
        knapsack_solver.SolverType.KNAPSACK_MULTIDIMENSION_BRANCH_AND_BOUND_SOLVER,
        'KnapsackORTools'
    )
    
    # Convertir en format OR-Tools
    values_ortools = values.copy()
    weights_ortools = [weights]  # Liste de listes pour multi-dimension
    capacities = [W]
    
    start_time = time.perf_counter()
    
    # Initialiser le solveur
    solver.init(values_ortools, weights_ortools, capacities)
    
    # Résoudre
    optimal_value = solver.solve()
    
    end_time = time.perf_counter()
    computation_time = end_time - start_time
    
    # Récupérer la solution
    solution = []
    total_weight = 0
    selected_items = []
    
    for i in range(n):
        if solver.best_solution_contains(i):
            solution.append(1)
            selected_items.append(i)
            total_weight = total_weight + weights[i]
        else:
            solution.append(0)
    
    results = {
        'optimal_value': optimal_value,
        'total_weight': total_weight,
        'selected_items': selected_items,
        'solution': solution,
        'computation_time': computation_time,
        'solver': 'OR-Tools'
    }
    
    return results


def compare_results(our_result, ortools_result, instance_name):
    """
    Compare nos résultats avec ceux de OR-Tools.
    
    Args:
        our_result (dict): Résultats de notre B&B
        ortools_result (dict): Résultats de OR-Tools
        instance_name (str): Nom de l'instance
        
    Returns:
        dict: Comparaison détaillée
    """
    comparison = {
        'instance': instance_name,
        'our_value': our_result['optimal_value'],
        'ortools_value': ortools_result['optimal_value'],
        'match': our_result['optimal_value'] == ortools_result['optimal_value'],
        'our_time': our_result['computation_time'],
        'ortools_time': ortools_result['computation_time'],
        'our_nodes': our_result['nodes_explored'],
        'difference': our_result['optimal_value'] - ortools_result['optimal_value']
    }
    
    return comparison


def validate_all_results(all_results, instances_data):
    """
    Valide tous les résultats avec OR-Tools.
    
    Args:
        all_results (dict): Résultats de nos expérimentations
        instances_data (dict): Données des instances
        
    Returns:
        dict: Résultats de validation pour toutes les instances
    """
    validation_results = {}
    
    print("\n" + "="*80)
    print("VALIDATION AVEC OR-TOOLS")
    print("="*80 + "\n")
    
    for filename in all_results:
        print(f"Validation de {filename.split('/')[-1]}...")
        
        # Données de l'instance
        W = instances_data[filename]['W']
        n = instances_data[filename]['n']
        weights = instances_data[filename]['weights']
        values = instances_data[filename]['values']
        
        # Résoudre avec OR-Tools
        ortools_result = solve_with_ortools(W, n, weights, values)
        
        # Comparer avec nos résultats (version avec tri)
        our_result = all_results[filename]['sorted']
        comparison = compare_results(our_result, ortools_result, filename.split('/')[-1])
        
        validation_results[filename] = {
            'ortools': ortools_result,
            'comparison': comparison
        }
        
        # Afficher résultat de validation
        if comparison['match']:
            print(f"  ✓ VALIDÉ - Valeur optimale: {comparison['our_value']}")
        else:
            print(f"  ✗ ERREUR - Notre valeur: {comparison['our_value']}, OR-Tools: {comparison['ortools_value']}")
        
        print(f"  Temps (Notre B&B): {comparison['our_time']:.10f}s")
        print(f"  Temps (OR-Tools): {comparison['ortools_time']:.10f}s")
    
    return validation_results


def display_validation_table(validation_results):
    """
    Affiche un tableau de validation comparatif.
    
    Args:
        validation_results (dict): Résultats de validation
    """
    from tabulate import tabulate
    
    print("\n" + "="*80)
    print("TABLEAU DE VALIDATION - COMPARAISON AVEC OR-TOOLS")
    print("="*80 + "\n")
    
    headers = ["Instance", "Notre valeur", "OR-Tools", "Validé?", "Notre temps", "OR-Tools temps", "Nœuds explorés"]
    table_data = []
    
    for filename in validation_results:
        comp = validation_results[filename]['comparison']
        
        status = "✓ OUI" if comp['match'] else "✗ NON"
        
        row = [
            comp['instance'],
            comp['our_value'],
            comp['ortools_value'],
            status,
            f"{comp['our_time']:.10f}",
            f"{comp['ortools_time']:.10f}",
            comp['our_nodes']
        ]
        table_data.append(row)
    
    print(tabulate(table_data, headers=headers, tablefmt="grid"))
    
    # Résumé de validation
    total = len(validation_results)
    validated = sum(1 for v in validation_results.values() if v['comparison']['match'])
    
    print(f"\n{'='*80}")
    print(f"RÉSUMÉ: {validated}/{total} instances validées avec succès")
    print(f"{'='*80}\n")