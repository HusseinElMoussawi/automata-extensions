r"""Exemple 54 : brzozowski()

Sortie attendue :

          | a  | b 
    ------+----+---
    →  q0 | q1 | q0
       q1 | q1 | q2
       q2 | q1 | q3
     * q3 | q1 | q0
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3}, input_symbols={'a', 'b'},
                transitions={0: {'a': {0, 1}, 'b': {0}}, 1: {'b': {2}}, 2: {'b': {3}}},
                initial_state=0, final_states={3})   # (a|b)*abb
print(N.brzozowski().transition_table())
