r"""Exemple 172 : union | , intersection & , difference - , complement ~

Sortie attendue :

    Language('aaa*b|ab*|b') Language('ab') ['b', 'aab'] True
"""

from automata_extensions import Language
L1, L2 = Language.from_regex("a*b"), Language.from_regex("ab*")
print(L1 | L2, L1 & L2, (L1 - L2).enumerate(3), (~L1).accepts("ba"))
