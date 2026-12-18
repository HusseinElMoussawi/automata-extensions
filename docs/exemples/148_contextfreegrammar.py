r"""Exemple 148 : ContextFreeGrammar

Sortie attendue :

    S → aSb | ε True
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
print(G, G.accepts('aabb'))
