r"""Exemple 140 : Grammar(nonterminals, terminals, rules, start)

Sortie attendue :

    S → aSb | ε ((('S',), ('a', 'S', 'b')), (('S',), ()))
"""

from automata_extensions.grammar import Grammar
G = Grammar({'S'}, {'a', 'b'}, {'S': ['aSb', 'ε']}, 'S')
print(G, G.rules)
