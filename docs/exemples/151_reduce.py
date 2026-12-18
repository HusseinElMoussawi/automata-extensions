r"""Exemple 151 : reduce()

Sortie attendue :

    S → a
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> a | C\nC -> Cc\nD -> d")
print(G.reduce())
