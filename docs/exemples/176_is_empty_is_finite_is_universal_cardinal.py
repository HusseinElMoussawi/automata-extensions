r"""Exemple 176 : is_empty / is_finite / is_universal / cardinality / len

Sortie attendue :

    False True False 4 4
"""

from automata_extensions import Language
L = Language.from_regex("(a|b)(a|b)")
print(L.is_empty(), L.is_finite(), L.is_universal(), L.cardinality(), len(L))
