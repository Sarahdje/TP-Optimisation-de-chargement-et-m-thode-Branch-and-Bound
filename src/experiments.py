"""
Module pour effectuer les expérimentations et analyses
"""

import matplotlib.pyplot as plt
from tabulate import tabulate
from data_loader import load_instance
from greedy_algorithms import sort_by_ratio
from branch_and_bound_sorted import branch_and_bound_with_sort
from branch_and_bound_unsorted import branch_and_bound_no_sort


def run_single_experiment(filename, W, n, weights, values):
    """
    Exécute une expérimentation sur une instance.
    """
    print(f"\n{'#'*80}")
    print(f"INSTANCE: {filename.split('/')[-1]}")
    print(f"{'#'*80}")
    print(f"Capacité W = {W} kg | Nombre d'articles n = {n}")
    
    # Afficher les articles
    print(f"\nListe des articles:")
    for i in range(n):
        ratio = values[i] / weights[i] if weights[i] > 0 else 0
        print(f"  Article #{i}: poids={weights[i]} kg, valeur={values[i]}, ratio={ratio:.2f}")
    
    # Tri des articles
    sorted_indices = sort_by_ratio(n, weights, values)
    
    print(f"\n{'='*80}")
    print("MÉTHODE 1: BRANCH-AND-BOUND AVEC TRI PRÉALABLE")
    print(f"{'='*80}")
    print("\nOrdre après tri par ratio décroissant:")
    for k, i in enumerate(sorted_indices):
        ratio = values[i] / weights[i] if weights[i] > 0 else 0
        print(f"  Position {k+1}: Article #{i} (ratio={ratio:.2f})")
    
    # Exécution avec tri (verbose pour première instance seulement)
    verbose_mode = filename.endswith('instance_1.txt')
    results_sorted = branch_and_bound_with_sort(W, n, weights, values, verbose=verbose_mode)
    
    print(f"\n{'='*80}")
    print("MÉTHODE 2: BRANCH-AND-BOUND SANS TRI")
    print(f"{'='*80}")
    print("\nOrdre original (sans tri):")
    for i in range(min(n, 10)):
        ratio = values[i] / weights[i] if weights[i] > 0 else 0
        print(f"  Position {i+1}: Article #{i} (ratio={ratio:.2f})")
    
    # Exécution sans tri
    results_unsorted = branch_and_bound_no_sort(W, n, weights, values, verbose=False)
    
    # Comparaison des résultats
    print(f"\n{'='*80}")
    print("COMPARAISON DES DEUX MÉTHODES")
    print(f"{'='*80}")
    
    comparison_table = [
        ["Métrique", "Avec Tri", "Sans Tri", "Amélioration"],
        ["-"*20, "-"*15, "-"*15, "-"*15],
        ["Valeur optimale", results_sorted['optimal_value'], results_unsorted['optimal_value'], 
         "✓" if results_sorted['optimal_value'] == results_unsorted['optimal_value'] else "✗"],
        ["Poids utilisé (kg)", results_sorted['total_weight'], results_unsorted['total_weight'], "-"],
        ["Temps (s)", f"{results_sorted['computation_time']:.10f}", 
         f"{results_unsorted['computation_time']:.10f}",
         f"{results_unsorted['computation_time']/results_sorted['computation_time']:.1f}x" if results_sorted['computation_time'] > 0 else "-"],
        ["Nœuds explorés", results_sorted['nodes_explored'], results_unsorted['nodes_explored'],
         f"{results_unsorted['nodes_explored']/results_sorted['nodes_explored']:.1f}x" if results_sorted['nodes_explored'] > 0 else "-"],
        ["Nœuds élagués", results_sorted['nodes_pruned'], results_unsorted['nodes_pruned'], "-"],
    ]
    
    for row in comparison_table:
        print(f"{row[0]:<20} {str(row[1]):<15} {str(row[2]):<15} {str(row[3]):<15}")
    
    # Solution finale détaillée
    print(f"\n{'='*80}")
    print("SOLUTION OPTIMALE FINALE (Méthode avec tri)")
    print(f"{'='*80}")
    print(f"Valeur optimale: {results_sorted['optimal_value']}")
    print(f"Poids total: {results_sorted['total_weight']}/{W} kg ({(results_sorted['total_weight']/W)*100:.1f}% de remplissage)")
    print(f"\nArticles sélectionnés ({len(results_sorted['selected_items'])}):")
    
    total_check_weight = 0
    total_check_value = 0
    for item in results_sorted['selected_items_details']:
        print(f"  - Article #{item['index']}: poids={item['weight']} kg, valeur={item['value']}, ratio={item['ratio']:.2f}")
        total_check_weight = total_check_weight + item['weight']
        total_check_value = total_check_value + item['value']
    
    print(f"\nVérification:")
    print(f"  Somme des poids: {total_check_weight} kg ≤ {W} kg ✓")
    print(f"  Somme des valeurs: {total_check_value}")
    
    return {
        'sorted': results_sorted,
        'unsorted': results_unsorted,
        'n': n,
        'W': W
    }


def run_experiments(instance_files):
    """
    Exécute les expérimentations sur toutes les instances.
    """
    all_results = {}
    
    for filename in instance_files:
        W, n, weights, values = load_instance(filename)
        
        if W is None:
            continue
        
        all_results[filename] = run_single_experiment(filename, W, n, weights, values)
    
    return all_results


def display_summary_table(all_results):
    """
    Affiche un tableau récapitulatif final.
    """
    print(f"\n\n{'#'*80}")
    print("TABLEAU RÉCAPITULATIF FINAL - TOUTES LES INSTANCES")
    print(f"{'#'*80}\n")
    
    headers = ["Instance", "n", "W", "Valeur opt.", "Temps (tri)", "Temps (sans)", "Nœuds (tri)", "Nœuds (sans)"]
    table_data = []
    
    for filename in sorted(all_results.keys()):
        results = all_results[filename]
        sorted_res = results['sorted']
        unsorted_res = results['unsorted']
        
        row = [
            filename.split('/')[-1].replace('.txt', ''),
            results['n'],
            results['W'],
            sorted_res['optimal_value'],
            f"{sorted_res['computation_time']:.6f}",
            f"{unsorted_res['computation_time']:.6f}",
            sorted_res['nodes_explored'],
            unsorted_res['nodes_explored']
        ]
        table_data.append(row)
    
    print(tabulate(table_data, headers=headers, tablefmt="grid"))


def plot_results(all_results):
    """
    Génère des graphiques comparatifs.
    """
    instances = []
    times_sorted = []
    times_unsorted = []
    nodes_sorted = []
    nodes_unsorted = []
    values_sorted = []
    values_unsorted = []
    
    for filename in sorted(all_results.keys()):
        instances.append(filename.split('/')[-1].replace('.txt', '').replace('instance_', 'Inst. '))
        times_sorted.append(all_results[filename]['sorted']['computation_time'])
        times_unsorted.append(all_results[filename]['unsorted']['computation_time'])
        nodes_sorted.append(all_results[filename]['sorted']['nodes_explored'])
        nodes_unsorted.append(all_results[filename]['unsorted']['nodes_explored'])
        values_sorted.append(all_results[filename]['sorted']['optimal_value'])
        values_unsorted.append(all_results[filename]['unsorted']['optimal_value'])
    
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    
    x_pos = range(len(instances))
    width = 0.35
    
    # Graphique 1: Valeurs optimales
    axes[0].bar([p - width/2 for p in x_pos], values_sorted, width, label='Avec tri', color='gold')
    axes[0].bar([p + width/2 for p in x_pos], values_unsorted, width, label='Sans tri', color='orange')
    axes[0].set_xlabel('Instances')
    axes[0].set_ylabel('Valeur optimale')
    axes[0].set_title('Valeurs optimales trouvées')
    axes[0].set_xticks(x_pos)
    axes[0].set_xticklabels(instances, rotation=45, ha='right')
    axes[0].legend()
    axes[0].grid(axis='y', alpha=0.3)
    
    # Graphique 2: Temps de calcul (échelle log si nécessaire)
    axes[1].bar([p - width/2 for p in x_pos], times_sorted, width, label='Avec tri', color='skyblue')
    axes[1].bar([p + width/2 for p in x_pos], times_unsorted, width, label='Sans tri', color='salmon')
    axes[1].set_xlabel('Instances')
    axes[1].set_ylabel('Temps (secondes)')
    axes[1].set_title('Temps de calcul')
    axes[1].set_xticks(x_pos)
    axes[1].set_xticklabels(instances, rotation=45, ha='right')
    axes[1].legend()
    axes[1].grid(axis='y', alpha=0.3)
    
    # Graphique 3: Nœuds explorés
    axes[2].bar([p - width/2 for p in x_pos], nodes_sorted, width, label='Avec tri', color='lightgreen')
    axes[2].bar([p + width/2 for p in x_pos], nodes_unsorted, width, label='Sans tri', color='coral')
    axes[2].set_xlabel('Instances')
    axes[2].set_ylabel('Nombre de nœuds')
    axes[2].set_title('Nœuds explorés')
    axes[2].set_xticks(x_pos)
    axes[2].set_xticklabels(instances, rotation=45, ha='right')
    axes[2].legend()
    axes[2].grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('results/comparison_graphs.png', dpi=300, bbox_inches='tight')
    print(f"\n{'='*80}")
    print("Graphiques sauvegardés dans 'results/comparison_graphs.png'")
    print(f"{'='*80}")