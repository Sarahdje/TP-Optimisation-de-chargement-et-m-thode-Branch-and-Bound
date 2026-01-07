# TP Branch-and-Bound: Problème du Sac-à-Dos

**Étudiante:** Djerrab Sarah  
**Niveau:** 4ème année Ingénieur  
**Cours:** Recherche Opérationnelle  
**Date:** Janvier 2026

---

## 📋 Description du projet

Ce projet implémente l'algorithme **Branch-and-Bound** pour résoudre le problème du sac-à-dos 0-1 (0-1 Knapsack Problem). Il s'agit d'un problème d'optimisation combinatoire NP-difficile où l'objectif est de maximiser la valeur totale des articles placés dans un conteneur sans dépasser sa capacité de poids.

Le projet compare deux variantes de l'algorithme Branch-and-Bound :
- **Avec tri préalable** : Articles triés par ratio valeur/poids décroissant
- **Sans tri** : Articles traités dans leur ordre original

Tous les résultats sont **validés avec OR-Tools**, un solveur de référence de Google.

---

## 🗂️ Structure du projet

```
Djerrab_Sarah_TP2/
│
├── README.md                          # Documentation du projet
├── requirements.txt                   # Dépendances Python
├── rapport.pdf                        # Rapport technique (4-6 pages)
├── .gitignore                         # Fichiers à ignorer par Git
│
├── src/                               # Code source
│   ├── __init__.py                    # Module d'initialisation
│   ├── data_loader.py                 # Lecture des fichiers d'instances
│   ├── greedy_algorithms.py           # Algorithmes gloutons (tri, fractionnaire, entier)
│   ├── branch_and_bound_sorted.py     # B&B avec tri préalable
│   ├── branch_and_bound_unsorted.py   # B&B sans tri
│   ├── validation.py                  # Validation avec OR-Tools
│   ├── experiments.py                 # Expérimentations et analyses
│   └── main.py                        # Programme principal avec menu interactif
│
├── instances/                         # Fichiers d'instances de test
│   ├── instance_1.txt                 # n=10, W=50 kg
│   ├── instance_2.txt                 # n=10, W=50 kg
│   ├── instance_3.txt                 # n=15, W=100 kg
│   └── instance_4.txt                 # n=25, W=300 kg
│
└── results/                           # Résultats générés (créé automatiquement)
    ├── instance_1_results.txt
    ├── instance_2_results.txt
    ├── instance_3_results.txt
    ├── instance_4_results.txt
    └── comparison_graphs.png
```

---

## 🚀 Installation et exécution

### Prérequis

- **Python 3.7 ou supérieur**
- **pip** (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner le dépôt GitHub**
   ```bash
   git clone https://github.com/Sarahdje/TP-Optimisation-de-chargement-et-m-thode-Branch-and-Bound.git
   cd TP-Optimisation-de-chargement-et-m-thode-Branch-and-Bound
   ```

2. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```
   
   Les dépendances incluent :
   - `numpy>=1.21.0` : Calculs numériques
   - `matplotlib>=3.5.0` : Visualisation
   - `tabulate>=0.9.0` : Tableaux formatés
   - `ortools>=9.5.2237` : Validation des résultats (solveur de référence)

3. **Vérifier la structure**
   
   Assurez-vous que le dossier `instances/` contient les 4 fichiers de test :
   - `instance_1.txt`
   - `instance_2.txt`
   - `instance_3.txt`
   - `instance_4.txt`

4. **Exécuter le programme**
   ```bash
   python src/main.py
   ```

---

## 🎮 Utilisation du programme

Le programme propose un **menu interactif** avec les options suivantes :

```
================================================================================
                    MENU - SÉLECTION D'INSTANCE
================================================================================
  [1] instance_1.txt       (n=10, W=50 kg)
  [2] instance_2.txt       (n=10, W=50 kg)
  [3] instance_3.txt       (n=15, W=100 kg)
  [4] instance_4.txt       (n=25, W=300 kg)
  [0] Traiter TOUTES les instances
  [9] Générer les graphiques (nécessite d'avoir traité toutes les instances)
  [Q] Quitter
================================================================================
```

### Options disponibles

- **[1-4]** : Traiter une instance spécifique avec affichage détaillé
- **[0]** : Traiter toutes les instances en mode batch (recommandé)
- **[9]** : Générer les graphiques comparatifs
- **[Q]** : Quitter le programme

### Exemple d'utilisation

1. **Traiter toutes les instances** (option recommandée)
   ```
   Votre choix: 0
   ```
   Cette option :
   - Résout les 4 instances
   - Compare les deux méthodes (avec/sans tri)
   - Valide avec OR-Tools
   - Affiche un tableau récapitulatif
   - Sauvegarde les résultats

2. **Générer les graphiques**
   ```
   Votre choix: 9
   ```
   Cette option crée un fichier `results/comparison_graphs.png` contenant :
   - Graphique des valeurs optimales
   - Graphique des temps de calcul (échelle log)
   - Graphique des nœuds explorés (échelle log)
   - Graphique des rapports de performance

3. **Analyser une instance en détail**
   ```
   Votre choix: 1
   ```
   Affiche les détails complets pour `instance_1.txt` (mode verbose)

---

## 📊 Résultats générés

Le programme génère automatiquement :

### Fichiers de résultats (`results/`)
- **`instance_X_results.txt`** : Résultats détaillés pour chaque instance
  - Valeur optimale
  - Temps de calcul
  - Nœuds explorés et élagués
  - Articles sélectionnés

### Graphiques (`results/comparison_graphs.png`)
- Comparaison visuelle des deux méthodes (avec/sans tri)
- 4 graphiques :
  1. Valeurs optimales trouvées
  2. Temps de calcul (échelle logarithmique)
  3. Nœuds explorés (échelle logarithmique)
  4. Rapports de performance (amélioration avec tri)

### Tableaux dans la console
- Tableau récapitulatif pour toutes les instances
- Tableau comparatif détaillé avec validation OR-Tools
- Statistiques de performance

---

## 📈 Exemple de résultats

Voici un exemple de sortie du programme (option [0]) :

```
================================================================================
TABLEAU RÉCAPITULATIF - TOUTES LES INSTANCES
================================================================================
+------------+-----+-----+-------------+--------------+------------+-----+----------+-----------+----------+-----------+
| Instance   |   n |   W |   Val.(tri) |   Val.(sans) |   Val.(OR) | ✓   |   T(tri) |   T(sans) |   N(tri) |   N(sans) |
+============+=====+=====+=============+==============+============+=====+==========+===========+==========+===========+
| instance_1 |  10 |  50 |         315 |          315 |        315 | ✓   | 6.7e-05  |  4.1e-05  |        1 |         1 |
+------------+-----+-----+-------------+--------------+------------+-----+----------+-----------+----------+-----------+
| instance_2 |  10 |  50 |         104 |          104 |        104 | ✓   | 0.000169 |  0.000949 |       42 |       216 |
+------------+-----+-----+-------------+--------------+------------+-----+----------+-----------+----------+-----------+
| instance_3 |  15 | 100 |         208 |          208 |        208 | ✓   | 0.000244 |  0.021733 |       31 |      4521 |
+------------+-----+-----+-------------+--------------+------------+-----+----------+-----------+----------+-----------+
| instance_4 |  25 | 300 |        1217 |         1217 |       1217 | ✓   | 0.000491 |  0.005666 |      124 |      1045 |
+------------+-----+-----+-------------+--------------+------------+-----+----------+-----------+----------+-----------+

================================================================================
RÉSUMÉ: 4/4 instances validées
================================================================================
```

**Observations** :
- ✅ Toutes les valeurs optimales sont **validées par OR-Tools**
- ⚡ Le tri améliore les performances de **5× à 146×** selon l'instance
- 🌳 Réduction massive du nombre de nœuds explorés avec le tri

---

## 🔧 Composants principaux

### 1. `data_loader.py`
- **`load_instance(filename)`** : Charge une instance depuis un fichier texte
- **`save_results(filename, results)`** : Sauvegarde les résultats dans un fichier

### 2. `greedy_algorithms.py`
- **`sort_by_ratio(n, weights, values)`** : Trie les articles par ratio valeur/poids décroissant
- **`greedy_fractional(...)`** : Algorithme glouton fractionnaire (borne supérieure)
- **`greedy_integer(...)`** : Algorithme glouton entier (borne inférieure, solution initiale)

### 3. `branch_and_bound_sorted.py`
- **Classe `Node`** : Représente un nœud dans l'arbre de recherche
- **`branch_and_bound_with_sort(...)`** : Implémentation B&B avec tri préalable
- Exploration DFS (Depth-First Search) avec priorité à la branche gauche
- Élagage basé sur les bornes supérieures et inférieures

### 4. `branch_and_bound_unsorted.py`
- **`branch_and_bound_no_sort(...)`** : Implémentation B&B sans tri préalable
- Branchement dans l'ordre original
- Bornes calculées avec indices triés (pour équité de comparaison)

### 5. `validation.py`
- **`solve_with_ortools(W, n, weights, values)`** : Résout avec OR-Tools
- **`compare_results(...)`** : Compare nos résultats avec OR-Tools
- **`validate_all_results(...)`** : Valide toutes les instances

### 6. `experiments.py`
- **`run_single_experiment(...)`** : Exécute une expérimentation sur une instance
- **`run_experiments(...)`** : Traite toutes les instances
- **`plot_results(...)`** : Génère les graphiques comparatifs

### 7. `main.py`
- Point d'entrée du programme
- Menu interactif pour la sélection d'instances
- Orchestration de toutes les expérimentations
- Affichage des tableaux comparatifs

---

## 📐 Méthode Branch-and-Bound implémentée

### Principe général

L'algorithme explore l'espace de recherche en construisant un arbre de décision où chaque nœud représente une décision partielle sur les articles.

### Composantes clés

1. **Prétraitement** : Tri des articles par ratio vi/wi décroissant
2. **Bornes** :
   - **Borne supérieure** : Relaxation linéaire (algorithme glouton fractionnaire)
   - **Borne inférieure** : Solution réalisable (algorithme glouton entier)
3. **Élagage** : Élimination des branches non prometteuses
   - Infaisabilité : poids > capacité
   - Borne insuffisante : UB ≤ LB
4. **Stratégie d'exploration** : DFS avec priorité à la branche gauche (prendre l'article)

### Pseudo-code simplifié

```
1. Trier articles par ratio v/w décroissant
2. Calculer borne inférieure (solution gloutonne)
3. Initialiser pile avec nœud racine
4. Tant que pile non vide:
   a. Extraire nœud courant
   b. Si UB(nœud) ≤ LB : élaguer
   c. Si tous articles traités : mettre à jour meilleure solution
   d. Sinon, créer deux branches:
      - Branche gauche : prendre l'article (si faisable)
      - Branche droite : ne pas prendre l'article
   e. Calculer UB pour chaque branche
   f. Ajouter à la pile si UB > LB
5. Retourner meilleure solution trouvée
```

---

## 📊 Métriques collectées

Pour chaque instance et chaque méthode, le programme mesure :

| Métrique | Description |
|----------|-------------|
| **Valeur optimale** | Valeur maximale trouvée |
| **Validation OR-Tools** | Comparaison avec solveur de référence ✓/✗ |
| **Temps de calcul** | Temps d'exécution en secondes (précision 10⁻¹⁰s) |
| **Nœuds explorés** | Nombre de nœuds visités dans l'arbre |
| **Nœuds élagués** | Nombre de branches éliminées |
| **Taux d'élagage** | Pourcentage de nœuds élagués |
| **Poids utilisé** | Poids total des articles sélectionnés |

---

## 🧪 Format des instances

Chaque fichier d'instance suit ce format :

```
W          # Capacité du conteneur (ligne 1)
n          # Nombre d'articles (ligne 2)
w1 v1      # Poids et valeur de l'article 1 (ligne 3)
w2 v2      # Poids et valeur de l'article 2 (ligne 4)
...
wn vn      # Poids et valeur de l'article n (ligne 2+n)
```

**Exemple** (`instance_1.txt`) :
```
50         # Capacité = 50 kg
10         # 10 articles
10 60      # Article 0: poids=10kg, valeur=60
20 100     # Article 1: poids=20kg, valeur=100
30 120     # Article 2: poids=30kg, valeur=120
...
```

---

## 📝 Analyse expérimentale

Le rapport technique (`rapport.pdf`) inclut :

1. **Introduction** : Formulation mathématique et présentation de la méthode
2. **Description de l'implémentation** : Structures de données, algorithmes, architecture
3. **Résultats expérimentaux** :
   - Validation avec OR-Tools (4/4 instances ✓)
   - Tableaux récapitulatifs
   - Graphiques comparatifs
4. **Analyse des questions** :
   - Impact de l'ordre des articles (amélioration 4× à 146×)
   - Qualité des bornes (taux d'élagage 38-49%)
   - Heuristique améliorée pour borne inférieure
5. **Conclusion** : Synthèse, limitations, pistes d'amélioration

---

## 🛠️ Technologies utilisées

| Technologie | Version | Utilisation |
|-------------|---------|-------------|
| **Python** | 3.7+ | Langage principal |
| **NumPy** | ≥1.21.0 | Calculs numériques |
| **Matplotlib** | ≥3.5.0 | Visualisation des résultats |
| **Tabulate** | ≥0.9.0 | Affichage de tableaux formatés |
| **OR-Tools** | ≥9.5.2237 | Solveur de référence (validation) |

---


## 🎓 Objectifs pédagogiques atteints

- ✅ Maîtrise de la méthode Branch-and-Bound
- ✅ Compréhension de l'importance des prétraitements (tri)
- ✅ Implémentation d'algorithmes d'optimisation complexes
- ✅ Analyse expérimentale rigoureuse
- ✅ Validation avec solveurs de référence
- ✅ Compétences en visualisation de données

---

## 👥 Auteur

**Djerrab Sarah**  
Groupe 01  
4ème année Ingénieur - Recherche Opérationnelle  
Janvier 2026

**Dépôt GitHub** : [https://github.com/Sarahdje/TP-Optimisation-de-chargement-et-m-thode-Branch-and-Bound.git](https://github.com/Sarahdje/TP-Optimisation-de-chargement-et-m-thode-Branch-and-Bound.git)

---

## 📧 Support

Pour toute question concernant ce projet :
- Consulter le rapport technique (`rapport.pdf`)
- Vérifier les commentaires dans le code source

---

## 📄 Licence

Ce projet est réalisé dans le cadre d'un travail pratique académique pour le cours de Recherche Opérationnelle.

---

**Dernière mise à jour** : Janvier 2026