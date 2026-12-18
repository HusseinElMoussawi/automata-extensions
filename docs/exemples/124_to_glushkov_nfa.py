r"""Exemple 124 : to_glushkov_nfa()

Sortie attendue :

         | a   | b   | c  
    -----+-----+-----+----
    →  0 | {1} | ∅   | ∅  
     * 1 | ∅   | {2} | {3}
     * 2 | ∅   | {2} | {3}
     * 3 | ∅   | {2} | {3}
"""

from automata_extensions import Regex
print(Regex("a(b|c)*").to_glushkov_nfa().transition_table())
