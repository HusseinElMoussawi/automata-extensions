r"""Exemple 83 : quotient_by(partition)

Sortie attendue :

    4 True
"""

from automata_extensions.fa import ExtendedDFA
B = ExtendedDFA(states={'A', 'B', 'C', 'D', 'E'}, input_symbols={'a', 'b'},
                transitions={'A': {'a': 'B', 'b': 'C'}, 'B': {'a': 'B', 'b': 'D'},
                             'C': {'a': 'B', 'b': 'C'}, 'D': {'a': 'B', 'b': 'E'},
                             'E': {'a': 'B', 'b': 'C'}},
                initial_state='A', final_states={'E'})   # A et C sont équivalents
Q = B.quotient_by([{'A', 'C'}, {'B'}, {'D'}, {'E'}])
print(len(Q.states), Q.language_equals(B))
