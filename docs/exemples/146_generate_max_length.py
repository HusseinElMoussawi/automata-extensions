r"""Exemple 146 : generate(max_length)

Sortie attendue :

    ['abc', 'aabbcc']
"""

from automata_extensions.grammar import Grammar
G = Grammar.from_string("S -> aSBC | aBC\nCB -> BC\naB -> ab\nbB -> bb\nbC -> bc\ncC -> cc")
print(G.generate(6))
