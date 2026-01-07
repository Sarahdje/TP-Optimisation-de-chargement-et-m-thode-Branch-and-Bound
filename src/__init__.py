"""
Module implémentant l'algorithme Branch-and-Bound pour le problème du sac-à-dos
Version simplifiée qui importe les deux versions principales
"""

from branch_and_bound_sorted import branch_and_bound_with_sort
from branch_and_bound_unsorted import branch_and_bound_no_sort

# Ré-exporter les fonctions principales pour une interface unifiée
__all__ = [
    'branch_and_bound_with_sort',
    'branch_and_bound_no_sort'
]