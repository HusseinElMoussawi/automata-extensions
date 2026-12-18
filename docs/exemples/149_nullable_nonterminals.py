r"""Exemple 149 : nullable_nonterminals()

Sortie attendue :

    ['A', 'B', 'S']
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> AB\nA -> a | ε\nB -> b | ε")
print(sorted(G.nullable_nonterminals()))
