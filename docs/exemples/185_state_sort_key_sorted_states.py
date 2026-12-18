r"""Exemple 185 : state_sort_key / sorted_states

Sortie attendue :

    [2, 'q0', 'q1', ('p', 1), frozenset({'a'})]
"""

from automata_extensions._utils import sorted_states
print(sorted_states({'q1', 2, frozenset({'a'}), ('p', 1), 'q0'}))
