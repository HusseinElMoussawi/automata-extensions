r"""Exemple 166 : to_tikz()

Sortie attendue :

    \Tree [.S a [.S $\varepsilon$ ] b ]
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
print(G.parse("ab").to_tikz())
