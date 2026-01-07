"""
Programme principal pour le TP Branch-and-Bound
Auteur: Djerrab Sarah - Groupe 01
"""

import os
from tabulate import tabulate
from data_loader import load_instance, save_results
from greedy_algorithms import sort_by_ratio
from branch_and_bound_sorted import branch_and_bound_with_sort
from branch_and_bound_unsorted import branch_and_bound_no_sort
from validation import solve_with_ortools
from experiments import plot_results


def display_menu(instance_files):
    """
    Affiche le menu de sélection d'instance.
    """
    print("\n" + "="*80)
    print(" "*20 + "MENU - SÉLECTION D'INSTANCE")
    print("="*80)
    
    for i, filename in enumerate(instance_files, 1):
        instance_name = filename.split('/')[-1]
        if os.path.exists(filename):
            W, n, _, _ = load_instance(filename)
            print(f"  [{i}] {instance_name:<20} (n={n}, W={W} kg)")
        else:
            print(f"  [{i}] {instance_name:<20} [FICHIER MANQUANT]")
    
    print(f"  [0] Traiter TOUTES les instances")
    print(f"  [9] Générer les graphiques (nécessite d'avoir traité toutes les instances)")
    print(f"  [Q] Quitter")
    print("="*80)


def display_comparative_table(results_sorted, results_unsorted, ortools_result, instance_name):
    """
    Affiche un tableau comparatif détaillé.
    """
    print(f"\n{'='*80}")
    print("TABLEAU COMPARATIF DÉTAILLÉ")
    print(f"{'='*80}")
    print(f"Instance: {instance_name}")
    print(f"{'='*80}\n")
    
    # Préparer les données du tableau
    headers = ["Métrique", "Avec Tri", "Sans Tri", "OR-Tools", "Validé?"]
    table_data = []
    
    # Valeur optimale
    ortools_val = ortools_result['optimal_value'] if ortools_result else "N/A"
    sorted_val = results_sorted['optimal_value']
    unsorted_val = results_unsorted['optimal_value']
    
    match_sorted_ortools = (ortools_val == "N/A") or (sorted_val == ortools_val)
    match_unsorted_ortools = (ortools_val == "N/A") or (unsorted_val == ortools_val)
    match_all = match_sorted_ortools and (sorted_val == unsorted_val)
    
    table_data.append([
        "Valeur optimale",
        sorted_val,
        unsorted_val,
        ortools_val,
        "✓" if match_all else "✗"
    ])
    
    # Poids utilisé
    ortools_weight = ortools_result['total_weight'] if ortools_result else "N/A"
    table_data.append([
        "Poids utilisé (kg)",
        results_sorted['total_weight'],
        results_unsorted['total_weight'],
        ortools_weight,
        "-"
    ])
    
    # Temps de calcul
    table_data.append([
        "Temps (secondes)",
        f"{results_sorted['computation_time']:.8f}",
        f"{results_unsorted['computation_time']:.8f}",
        f"{ortools_result['computation_time']:.8f}" if ortools_result else "N/A",
        f"Rapport: {results_unsorted['computation_time']/results_sorted['computation_time']:.2f}x" if results_sorted['computation_time'] > 0 else "-"
    ])
    
    # Nœuds explorés
    table_data.append([
        "Nœuds explorés",
        results_sorted['nodes_explored'],
        results_unsorted['nodes_explored'],
        "N/A",
        f"Rapport: {unsorted_val/sorted_val:.2f}x" if sorted_val > 0 else "-"
    ])
    
    # Nœuds élagués
    table_data.append([
        "Nœuds élagués",
        results_sorted['nodes_pruned'],
        results_unsorted['nodes_pruned'],
        "N/A",
        "-"
    ])
    
    # Taux d'élagage
    pruned_rate_sorted = results_sorted['nodes_pruned'] / (results_sorted['nodes_explored'] + results_sorted['nodes_pruned']) * 100 if (results_sorted['nodes_explored'] + results_sorted['nodes_pruned']) > 0 else 0
    pruned_rate_unsorted = results_unsorted['nodes_pruned'] / (results_unsorted['nodes_explored'] + results_unsorted['nodes_pruned']) * 100 if (results_unsorted['nodes_explored'] + results_unsorted['nodes_pruned']) > 0 else 0
    
    table_data.append([
        "Taux d'élagage (%)",
        f"{pruned_rate_sorted:.1f}%",
        f"{pruned_rate_unsorted:.1f}%",
        "N/A",
        f"Différence: {pruned_rate_unsorted - pruned_rate_sorted:+.1f}%"
    ])
    
    # Afficher le tableau
    print(tabulate(table_data, headers=headers, tablefmt="grid"))
    
    # Conclusion
    print(f"\n{'='*80}")
    if match_all:
        print("✓ VALIDATION: Toutes les méthodes trouvent la même valeur optimale!")
    else:
        if not match_sorted_ortools:
            print(f"✗ ERREUR: 'Avec Tri' ({sorted_val}) ≠ OR-Tools ({ortools_val})")
        if not match_unsorted_ortools:
            print(f"✗ ERREUR: 'Sans Tri' ({unsorted_val}) ≠ OR-Tools ({ortools_val})")
        if sorted_val != unsorted_val:
            print(f"✗ ERREUR: 'Avec Tri' ({sorted_val}) ≠ 'Sans Tri' ({unsorted_val})")
    print(f"{'='*80}")


def run_single_instance(filename, W, n, weights, values, all_results=None):
    """
    Traite une seule instance avec détails complets.
    """
    instance_name = filename.split('/')[-1].replace('.txt', '')
    
    print(f"\n{'#'*80}")
    print(f"INSTANCE: {instance_name}")
    print(f"{'#'*80}")
    print(f"Capacité: W = {W} kg | Nombre d'articles: n = {n}\n")
    
    # Afficher les articles
    print("Articles disponibles:")
    print("-" * 70)
    for i in range(n):
        ratio = values[i] / weights[i] if weights[i] > 0 else 0
        print(f"  #{i:2d} | Poids: {weights[i]:3d} kg | Valeur: {values[i]:3d} | Ratio: {ratio:.2f}")
    
    # Tri
    sorted_indices = sort_by_ratio(n, weights, values)
    
    print(f"\n{'='*80}")
    print("MÉTHODE 1: BRANCH-AND-BOUND AVEC TRI PRÉALABLE")
    print(f"{'='*80}")
    
    print("\nOrdre après tri par ratio décroissant:")
    for k in range(min(10, n)):
        i = sorted_indices[k]
        ratio = values[i] / weights[i] if weights[i] > 0 else 0
        print(f"  Position {k+1}: Article #{i} (ratio={ratio:.2f})")
    if n > 10:
        print(f"  ... ({n-10} autres articles)")
    
    # Exécution avec tri (VERBOSE seulement pour les petites instances)
    verbose = n <= 15  # Afficher les détails seulement pour les petites instances
    results_sorted = branch_and_bound_with_sort(
        W, n, weights, values,
        verbose=verbose
    )
    
    print(f"\n{'='*80}")
    print("MÉTHODE 2: BRANCH-AND-BOUND SANS TRI")
    print(f"{'='*80}")
    
    print("\nOrdre original (sans tri):")
    for i in range(min(10, n)):
        ratio = values[i] / weights[i] if weights[i] > 0 else 0
        print(f"  Position {i+1}: Article #{i} (ratio={ratio:.2f})")
    if n > 10:
        print(f"  ... ({n-10} autres articles)")
    
    # Exécution sans tri
    results_unsorted = branch_and_bound_no_sort(
        W, n, weights, values,
        verbose=verbose
    )
    
    # Validation OR-Tools
    print(f"\n{'='*80}")
    print("VALIDATION AVEC OR-TOOLS")
    print(f"{'='*80}\n")
    
    try:
        ortools_result = solve_with_ortools(W, n, weights, values)
        print(f"Valeur optimale OR-Tools: {ortools_result['optimal_value']}")
        print(f"Temps OR-Tools: {ortools_result['computation_time']:.10f}s")
    except Exception as e:
        ortools_result = None
        print(f"⚠ OR-Tools non disponible: {e}")
    
    # Afficher le tableau comparatif
    display_comparative_table(results_sorted, results_unsorted, ortools_result, instance_name)
    
    # Sauvegarder les résultats
    output_file = f"results/{instance_name}_results.txt"
    save_results(output_file, results_sorted)
    print(f"\nRésultats sauvegardés: {output_file}")
    
    # Stocker pour les graphiques si demandé
    if all_results is not None:
        all_results[instance_name] = {
            'sorted': results_sorted,
            'unsorted': results_unsorted,
            'ortools': ortools_result,
            'n': n,
            'W': W
        }
    
    return results_sorted, results_unsorted, ortools_result


def run_all_instances(instance_files):
    """
    Traite toutes les instances (mode rapide).
    """
    print(f"\n{'#'*80}")
    print("TRAITEMENT DE TOUTES LES INSTANCES")
    print(f"{'#'*80}\n")
    
    all_results = {}
    results_table = []
    
    for filename in instance_files:
        if not os.path.exists(filename):
            print(f"Fichier manquant: {filename}")
            continue
        
        instance_name = filename.split('/')[-1].replace('.txt', '')
        print(f"Traitement: {instance_name}...")
        
        W, n, weights, values = load_instance(filename)
        
        results_sorted = branch_and_bound_with_sort(W, n, weights, values, verbose=False)
        results_unsorted = branch_and_bound_no_sort(W, n, weights, values, verbose=False)
        
        try:
            ortools_result = solve_with_ortools(W, n, weights, values)
            ortools_val = ortools_result['optimal_value']
            ortools_time = ortools_result['computation_time']
        except:
            ortools_val = "N/A"
            ortools_time = "N/A"
            ortools_result = None
        
        match = results_sorted['optimal_value'] == results_unsorted['optimal_value']
        if ortools_val != "N/A":
            match = match and (results_sorted['optimal_value'] == ortools_val)
        
        status = "✓" if match else "✗"
        print(f"  {instance_name}: {status}")
        
        results_table.append([
            instance_name,
            n,
            W,
            results_sorted['optimal_value'],
            results_unsorted['optimal_value'],
            ortools_val,
            status,
            f"{results_sorted['computation_time']:.6f}",
            f"{results_unsorted['computation_time']:.6f}",
            results_sorted['nodes_explored'],
            results_unsorted['nodes_explored']
        ])
        
        # Stocker pour les graphiques
        all_results[instance_name] = {
            'sorted': results_sorted,
            'unsorted': results_unsorted,
            'ortools': ortools_result,
            'n': n,
            'W': W
        }
        
        # Sauvegarder
        output_file = f"results/{instance_name}_results.txt"
        save_results(output_file, results_sorted)
    
    # Afficher le tableau récapitulatif
    print(f"\n{'='*80}")
    print("TABLEAU RÉCAPITULATIF - TOUTES LES INSTANCES")
    print(f"{'='*80}\n")
    
    headers = ["Instance", "n", "W", "Val.(tri)", "Val.(sans)", "Val.(OR)", "✓", "T(tri)", "T(sans)", "N(tri)", "N(sans)"]
    print(tabulate(results_table, headers=headers, tablefmt="grid"))
    
    validated = sum(1 for row in results_table if row[6] == "✓")
    total = len(results_table)
    
    print(f"\n{'='*80}")
    print(f"RÉSUMÉ: {validated}/{total} instances validées")
    print(f"{'='*80}")
    
    return all_results


def generate_graphics(all_results):
    """
    Génère les graphiques comparatifs.
    """
    if not all_results:
        print("\n❌ Aucune donnée disponible pour générer les graphiques!")
        print("   Veuillez d'abord traiter toutes les instances (option 0).")
        return
    
    print(f"\n{'#'*80}")
    print("GÉNÉRATION DES GRAPHIQUES")
    print(f"{'#'*80}\n")
    
    try:
        # Créer le répertoire results s'il n'existe pas
        if not os.path.exists('results'):
            os.makedirs('results')
        
        # Préparer les données pour les graphiques
        instances = []
        times_sorted = []
        times_unsorted = []
        nodes_sorted = []
        nodes_unsorted = []
        values_sorted = []
        values_unsorted = []
        
        for instance_name in sorted(all_results.keys()):
            results = all_results[instance_name]
            instances.append(instance_name)
            times_sorted.append(results['sorted']['computation_time'])
            times_unsorted.append(results['unsorted']['computation_time'])
            nodes_sorted.append(results['sorted']['nodes_explored'])
            nodes_unsorted.append(results['unsorted']['nodes_explored'])
            values_sorted.append(results['sorted']['optimal_value'])
            values_unsorted.append(results['unsorted']['optimal_value'])
        
        # Importer matplotlib
        import matplotlib.pyplot as plt
        
        # Créer les graphiques
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        x_pos = range(len(instances))
        width = 0.35
        
        # Graphique 1: Valeurs optimales
        axes[0, 0].bar([p - width/2 for p in x_pos], values_sorted, width, label='Avec tri', color='gold', alpha=0.8)
        axes[0, 0].bar([p + width/2 for p in x_pos], values_unsorted, width, label='Sans tri', color='orange', alpha=0.8)
        axes[0, 0].set_xlabel('Instances')
        axes[0, 0].set_ylabel('Valeur optimale')
        axes[0, 0].set_title('Valeurs optimales trouvées')
        axes[0, 0].set_xticks(x_pos)
        axes[0, 0].set_xticklabels(instances, rotation=45, ha='right')
        axes[0, 0].legend()
        axes[0, 0].grid(axis='y', alpha=0.3)
        
        # Graphique 2: Temps de calcul (échelle log)
        axes[0, 1].bar([p - width/2 for p in x_pos], times_sorted, width, label='Avec tri', color='skyblue', alpha=0.8)
        axes[0, 1].bar([p + width/2 for p in x_pos], times_unsorted, width, label='Sans tri', color='salmon', alpha=0.8)
        axes[0, 1].set_xlabel('Instances')
        axes[0, 1].set_ylabel('Temps (secondes, échelle log)')
        axes[0, 1].set_title('Temps de calcul (échelle logarithmique)')
        axes[0, 1].set_yscale('log')
        axes[0, 1].set_xticks(x_pos)
        axes[0, 1].set_xticklabels(instances, rotation=45, ha='right')
        axes[0, 1].legend()
        axes[0, 1].grid(axis='y', alpha=0.3)
        
        # Graphique 3: Nœuds explorés (échelle log)
        axes[1, 0].bar([p - width/2 for p in x_pos], nodes_sorted, width, label='Avec tri', color='lightgreen', alpha=0.8)
        axes[1, 0].bar([p + width/2 for p in x_pos], nodes_unsorted, width, label='Sans tri', color='coral', alpha=0.8)
        axes[1, 0].set_xlabel('Instances')
        axes[1, 0].set_ylabel('Nombre de nœuds (échelle log)')
        axes[1, 0].set_title('Nœuds explorés (échelle logarithmique)')
        axes[1, 0].set_yscale('log')
        axes[1, 0].set_xticks(x_pos)
        axes[1, 0].set_xticklabels(instances, rotation=45, ha='right')
        axes[1, 0].legend()
        axes[1, 0].grid(axis='y', alpha=0.3)
        
        # Graphique 4: Rapport de performance
        speedup_ratios = []
        nodes_ratios = []
        for i in range(len(instances)):
            if times_sorted[i] > 0:
                speedup = times_unsorted[i] / times_sorted[i]
                speedup_ratios.append(speedup)
            if nodes_sorted[i] > 0:
                nodes_ratio = nodes_unsorted[i] / nodes_sorted[i]
                nodes_ratios.append(nodes_ratio)
        
        if speedup_ratios:
            axes[1, 1].plot(range(len(speedup_ratios)), speedup_ratios, 'b-o', label='Temps (sans tri / avec tri)')
        if nodes_ratios:
            axes[1, 1].plot(range(len(nodes_ratios)), nodes_ratios, 'r-s', label='Nœuds (sans tri / avec tri)')
        
        axes[1, 1].set_xlabel('Instances')
        axes[1, 1].set_ylabel('Rapport de performance')
        axes[1, 1].set_title('Amélioration avec le tri')
        axes[1, 1].set_xticks(range(len(instances)))
        axes[1, 1].set_xticklabels(instances, rotation=45, ha='right')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)
        axes[1, 1].axhline(y=1, color='gray', linestyle='--', alpha=0.5)
        
        plt.suptitle('Comparaison Branch-and-Bound: Avec Tri vs Sans Tri', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        # Sauvegarder les graphiques
        output_file = 'results/comparison_graphs.png'
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Graphiques générés avec succès!")
        print(f"  Fichier: {output_file}")
        print(f"\n  Statistiques des graphiques:")
        print(f"  - Nombre d'instances: {len(instances)}")
        print(f"  - Temps moyen (avec tri): {sum(times_sorted)/len(times_sorted):.6f}s")
        print(f"  - Temps moyen (sans tri): {sum(times_unsorted)/len(times_unsorted):.6f}s")
        print(f"  - Nœuds moyens (avec tri): {sum(nodes_sorted)/len(nodes_sorted):.0f}")
        print(f"  - Nœuds moyens (sans tri): {sum(nodes_unsorted)/len(nodes_unsorted):.0f}")
        
    except Exception as e:
        print(f"❌ Erreur lors de la génération des graphiques: {e}")
        print("   Assurez-vous que matplotlib est installé: pip install matplotlib")


def main():
    """
    Fonction principale avec menu interactif.
    """
    print("\n" + "="*80)
    print(" "*15 + "TP: OPTIMISATION PAR BRANCH-AND-BOUND")
    print(" "*10 + "Problème du sac-à-dos (0-1 Knapsack Problem)")
    print(" "*25 + "Par: Djerrab Sarah - Groupe 01")
    print("="*80)
    
    if not os.path.exists('results'):
        os.makedirs('results')
    
    instance_files = [
        'instances/instance_1.txt',
        'instances/instance_2.txt',
        'instances/instance_3.txt',
        'instances/instance_4.txt'
    ]
    
    existing_files = [f for f in instance_files if os.path.exists(f)]
    
    if len(existing_files) == 0:
        print("\n❌ Aucun fichier d'instance trouvé dans 'instances/'!")
        print("   Veuillez créer un dossier 'instances' avec les fichiers:")
        print("   - instance_1.txt")
        print("   - instance_2.txt")
        print("   - instance_3.txt")
        print("   - instance_4.txt")
        return
    
    all_results = {}
    
    while True:
        display_menu(existing_files)
        
        choice = input("\nVotre choix: ").strip().upper()
        
        if choice == 'Q':
            print("\n👋 Au revoir!\n")
            break
        
        if choice == '0':
            all_results = run_all_instances(existing_files)
            continue
        
        if choice == '9':
            generate_graphics(all_results)
            continue
        
        try:
            index = int(choice) - 1
            if 0 <= index < len(existing_files):
                filename = existing_files[index]
                W, n, weights, values = load_instance(filename)
                run_single_instance(filename, W, n, weights, values, all_results)
                
                # Demander si l'utilisateur veut continuer
                while True:
                    continue_choice = input("\nQue voulez-vous faire? (M=Menu, Q=Quitter): ").strip().upper()
                    if continue_choice == 'M':
                        break
                    elif continue_choice == 'Q':
                        print("\n👋 Au revoir!\n")
                        return
                    else:
                        print("❌ Choix invalide!")
            else:
                print("\n❌ Choix invalide!")
        except ValueError:
            print("\n❌ Veuillez entrer un nombre valide!")
    
    print(f"\n{'='*80}")
    print(" "*20 + "✓ PROGRAMME TERMINÉ")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    main()