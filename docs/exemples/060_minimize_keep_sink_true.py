r"""Exemple 60 : minimize(keep_sink=True)

Sortie attendue :

             | a | b    
    ---------+---+------
       B     | B | D    
       D     | B | E    
     * E     | B | {A,C}
    →  {A,C} | B | {A,C}
"""

from automata_extensions.fa import ExtendedDFA
B = ExtendedDFA(states={'A', 'B', 'C', 'D', 'E'}, input_symbols={'a', 'b'},
                transitions={'A': {'a': 'B', 'b': 'C'}, 'B': {'a': 'B', 'b': 'D'},
                             'C': {'a': 'B', 'b': 'C'}, 'D': {'a': 'B', 'b': 'E'},
                             'E': {'a': 'B', 'b': 'C'}},
                initial_state='A', final_states={'E'})   # A et C sont équivalents
print(B.minimize().transition_table())
