r"""Exemple 182 : random_nfa(n_states, alphabet, seed, ...)

Sortie attendue :

         | a   | b  
    -----+-----+----
    →  0 | {2} | {0}
     * 1 | ∅   | {2}
     * 2 | ∅   | ∅
"""

from automata_extensions import random_nfa
print(random_nfa(3, seed=2).transition_table())
