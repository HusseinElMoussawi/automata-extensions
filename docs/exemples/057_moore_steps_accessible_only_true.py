r"""Exemple 57 : moore_steps(accessible_only=True)

Sortie attendue :

    0 [['A', 'B', 'C', 'D'], ['E']]
    1 [['A', 'B', 'C'], ['D'], ['E']]
    2 [['A', 'C'], ['B'], ['D'], ['E']]
"""

from automata_extensions.fa import ExtendedDFA
B = ExtendedDFA(states={'A', 'B', 'C', 'D', 'E'}, input_symbols={'a', 'b'},
                transitions={'A': {'a': 'B', 'b': 'C'}, 'B': {'a': 'B', 'b': 'D'},
                             'C': {'a': 'B', 'b': 'C'}, 'D': {'a': 'B', 'b': 'E'},
                             'E': {'a': 'B', 'b': 'C'}},
                initial_state='A', final_states={'E'})   # A et C sont équivalents
for i, p in enumerate(B.moore_steps()):
    print(i, [sorted(b) for b in p])
