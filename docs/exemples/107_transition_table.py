r"""Exemple 107 : transition_table()

Sortie attendue :

         | a   | b   | ε  
    -----+-----+-----+----
    →  0 | {0} | {0} | {1}
       1 | {2} | ∅   | ∅  
       2 | ∅   | {3} | ∅  
       3 | ∅   | {4} | ∅  
     * 4 | ∅   | ∅   | ∅
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3, 4}, input_symbols={'a', 'b'},
                transitions={0: {'': {1}, 'a': {0}, 'b': {0}}, 1: {'a': {2}},
                             2: {'b': {3}}, 3: {'b': {4}}},
                initial_state=0, final_states={4})   # (a|b)*abb, avec une ε-transition
print(N.transition_table())
