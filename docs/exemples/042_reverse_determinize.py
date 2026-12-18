r"""Exemple 42 : reverse_determinize()

Sortie attendue :

          | a  | b 
    ------+----+---
    →  q0 | —  | q1
       q1 | —  | q2
       q2 | q3 | — 
     * q3 | q3 | q3
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3}, input_symbols={'a', 'b'},
                transitions={0: {'a': {0, 1}, 'b': {0}}, 1: {'b': {2}}, 2: {'b': {3}}},
                initial_state=0, final_states={3})   # (a|b)*abb
print(N.reverse_determinize().relabel().transition_table())
