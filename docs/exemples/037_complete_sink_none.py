r"""Exemple 37 : complete(sink=None)

Sortie attendue :

             | a     | b    
    ---------+-------+------
       puits | puits | puits
    →  q0    | q1    | puits
       q1    | puits | q2   
     * q2    | q2    | puits
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
print(A.complete().transition_table())
