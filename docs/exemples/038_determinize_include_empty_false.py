r"""Exemple 38 : determinize(include_empty=False)

Sortie attendue :

             | a     | b    
    ---------+-------+------
    →  {0}   | {0,1} | {0}  
       {0,1} | {0,1} | {0,2}
       {0,2} | {0,1} | {0,3}
     * {0,3} | {0,1} | {0}
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3}, input_symbols={'a', 'b'},
                transitions={0: {'a': {0, 1}, 'b': {0}}, 1: {'b': {2}}, 2: {'b': {3}}},
                initial_state=0, final_states={3})   # (a|b)*abb
print(N.determinize().transition_table())
