r"""Exemple 163 : word() / height() / size()

Sortie attendue :

    aabb 3 8
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
t = G.parse("aabb")
print(t.word(), t.height(), t.size())
