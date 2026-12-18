r"""Exemple 150 : productive_nonterminals() / accessible_nonterminals()

Sortie attendue :

    ['D', 'S'] ['C', 'S']
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> a | C\nC -> Cc\nD -> d")
print(sorted(G.productive_nonterminals()), sorted(G.accessible_nonterminals()))
