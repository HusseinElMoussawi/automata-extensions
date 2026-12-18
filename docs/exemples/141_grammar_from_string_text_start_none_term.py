r"""Exemple 141 : Grammar.from_string(text, start=None, terminals=None)

Sortie attendue :

    S ['B', 'C', 'S'] ['a', 'b', 'c']
"""

from automata_extensions.grammar import Grammar
G = Grammar.from_string('''
S -> aSBC | aBC
CB -> BC
aB -> ab
bB -> bb
bC -> bc
cC -> cc''')
print(G.start, sorted(G.nonterminals), sorted(G.terminals))
