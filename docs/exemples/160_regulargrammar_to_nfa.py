r"""Exemple 160 : RegularGrammar / to_nfa()

Sortie attendue :

         | a   | b  
    -----+-----+----
     * A | ∅   | {A}
     * F | ∅   | ∅  
    →  S | {S} | {A}
"""

from automata_extensions.grammar import RegularGrammar
G = RegularGrammar.from_string("S -> aS | bA\nA -> bA | ε")
print(G.to_nfa().transition_table())
