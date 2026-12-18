r"""Exemple 162 : ParseTree, Node, Leaf

Sortie attendue :

    S(a S(ε) b) ab
"""

from automata_extensions.grammar import ParseTree, Node, Leaf
t = ParseTree(Node('S', [Leaf('a'), Node('S', [Leaf('ε')]), Leaf('b')]))
print(t, t.word())
