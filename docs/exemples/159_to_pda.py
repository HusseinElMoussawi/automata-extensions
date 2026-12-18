r"""Exemple 159 : to_pda()

Sortie attendue :

    ExtendedNPDA True False
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
P = G.to_pda()
print(type(P).__name__, P.accepts_input('aabb'), P.accepts_input('abb'))
