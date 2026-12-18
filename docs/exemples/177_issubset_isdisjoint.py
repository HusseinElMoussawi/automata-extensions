r"""Exemple 177 : == , <= , < , issubset, isdisjoint

Sortie attendue :

    True True True True
"""

from automata_extensions import Language
L = Language.from_regex("ab")
print(L == Language.from_regex("a(b)"), L <= Language.from_regex("a*b*"),
      L.issubset("a*b*"), L.isdisjoint("b+"))
