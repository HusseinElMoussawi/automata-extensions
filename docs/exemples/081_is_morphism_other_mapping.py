r"""Exemple 81 : is_morphism(other, mapping)

Sortie attendue :

    True
"""

from automata_extensions.fa import ExtendedDFA
B = ExtendedDFA(states={'A', 'B', 'C', 'D', 'E'}, input_symbols={'a', 'b'},
                transitions={'A': {'a': 'B', 'b': 'C'}, 'B': {'a': 'B', 'b': 'D'},
                             'C': {'a': 'B', 'b': 'C'}, 'D': {'a': 'B', 'b': 'E'},
                             'E': {'a': 'B', 'b': 'C'}},
                initial_state='A', final_states={'E'})   # A et C sont équivalents
M = B.minimize()
phi = {'A': frozenset({'A', 'C'}), 'B': 'B', 'C': frozenset({'A', 'C'}), 'D': 'D', 'E': 'E'}
print(B.is_morphism(M, phi))
