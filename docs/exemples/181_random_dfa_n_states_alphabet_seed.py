r"""Exemple 181 : random_dfa(n_states, alphabet, seed, ...)

Sortie attendue :

          | a  | b 
    ------+----+---
    →* q0 | q1 | q3
       q1 | q2 | q3
       q2 | q3 | q1
       q3 | q0 | q3
"""

from automata_extensions import random_dfa
A = random_dfa(4, seed=1)
print(A.transition_table())
