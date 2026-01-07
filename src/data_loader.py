"""
Module de lecture des données depuis les fichiers d'instances
"""

def load_instance(filename):
    """
    Charge une instance du problème du sac-à-dos depuis un fichier.
    
    Args:
        filename (str): Chemin vers le fichier d'instance
        
    Returns:
        tuple: (W, n, weights, values)
            - W: capacité du conteneur
            - n: nombre d'articles
            - weights: liste des poids des articles
            - values: liste des valeurs des articles
    """
    try:
        with open(filename, 'r') as f:
            lines = f.readlines()
        
        # Ligne 1: Capacité W
        W = int(lines[0].strip())
        
        # Ligne 2: Nombre d'articles n
        n = int(lines[1].strip())
        
        # Lignes suivantes: poids et valeur de chaque article
        weights = []
        values = []
        
        for i in range(2, 2 + n):
            parts = lines[i].strip().split()
            weight = int(parts[0])
            value = int(parts[1])
            weights.append(weight)
            values.append(value)
        
        return W, n, weights, values
    
    except FileNotFoundError:
        print(f"Erreur: Le fichier {filename} n'existe pas.")
        return None, None, None, None
    except Exception as e:
        print(f"Erreur lors de la lecture du fichier: {e}")
        return None, None, None, None


def save_results(filename, results):
    """
    Sauvegarde les résultats dans un fichier.
    
    Args:
        filename (str): Nom du fichier de sortie
        results (dict): Dictionnaire contenant les résultats
    """
    try:
        with open(filename, 'w') as f:
            f.write("=== Résultats de l'optimisation ===\n\n")
            f.write(f"Valeur optimale: {results['optimal_value']}\n")
            f.write(f"Temps de calcul: {results['computation_time']:.4f} secondes\n")
            f.write(f"Noeuds explorés: {results['nodes_explored']}\n")
            f.write(f"Noeuds élagués: {results['nodes_pruned']}\n")
            f.write(f"\nSolution optimale:\n")
            f.write(f"Articles sélectionnés: {results['selected_items']}\n")
            f.write(f"Poids total: {results['total_weight']}\n")
        print(f"Résultats sauvegardés dans {filename}")
    except Exception as e:
        print(f"Erreur lors de la sauvegarde: {e}")