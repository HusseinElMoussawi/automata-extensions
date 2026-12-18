r"""Exemple 80 : residual_automaton()

Sortie attendue :

          | a  | b 
    ------+----+---
       a  | aa | a 
       aa | ε  | aa
    →* ε  | a  | ε
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1, 2}, input_symbols={'a', 'b'},
                transitions={0: {'a': 1, 'b': 0}, 1: {'a': 2, 'b': 1}, 2: {'a': 0, 'b': 2}},
                initial_state=0, final_states={0})   # nombre de a multiple de 3
print(A.residual_automaton().transition_table())
