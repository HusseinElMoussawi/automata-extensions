r"""Exemple 82 : find_morphism(other)

Sortie attendue :

    {'A': '{A,C}', 'B': 'B', 'C': '{A,C}', 'D': 'D', 'E': 'E'}
"""

from automata_extensions.fa import ExtendedDFA
B = ExtendedDFA(states={'A', 'B', 'C', 'D', 'E'}, input_symbols={'a', 'b'},
                transitions={'A': {'a': 'B', 'b': 'C'}, 'B': {'a': 'B', 'b': 'D'},
                             'C': {'a': 'B', 'b': 'C'}, 'D': {'a': 'B', 'b': 'E'},
                             'E': {'a': 'B', 'b': 'C'}},
                initial_state='A', final_states={'E'})   # A et C sont équivalents
from automata_extensions._utils import format_state
phi = B.find_morphism(B.minimize())
print({q: format_state(image) for q, image in sorted(phi.items())})
