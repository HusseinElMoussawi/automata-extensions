r"""Exemple 142 : productions(lhs)

Sortie attendue :

    [('a', 'S', 'b'), ()]
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
print(G.productions('S'))
