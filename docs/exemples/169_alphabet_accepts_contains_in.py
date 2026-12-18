r"""Exemple 169 : alphabet / accepts / contains / in

Sortie attendue :

    ['a', 'b'] True False True
"""

from automata_extensions import Language
L = Language.from_regex("(a|b)*abb")
print(sorted(L.alphabet), L.accepts("babb"), L.contains("ab"), "abb" in L)
