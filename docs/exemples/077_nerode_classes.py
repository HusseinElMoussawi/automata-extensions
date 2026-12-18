r"""Exemple 77 : nerode_classes()

Sortie attendue :

    '' ['A', 'C']
    'a' ['B']
    'ab' ['D']
    'abb' ['E']
"""

from automata_extensions.fa import ExtendedDFA
B = ExtendedDFA(states={'A', 'B', 'C', 'D', 'E'}, input_symbols={'a', 'b'},
                transitions={'A': {'a': 'B', 'b': 'C'}, 'B': {'a': 'B', 'b': 'D'},
                             'C': {'a': 'B', 'b': 'C'}, 'D': {'a': 'B', 'b': 'E'},
                             'E': {'a': 'B', 'b': 'C'}},
                initial_state='A', final_states={'E'})   # A et C sont équivalents
for word, block in B.nerode_classes().items():
    print(repr(word), sorted(block))
