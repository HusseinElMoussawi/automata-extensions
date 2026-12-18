r"""Exemple 173 : concatenate + , star, plus, reverse

Sortie attendue :

    Language('ab') Language('(ab)*') Language('aa*') Language('ba')
"""

from automata_extensions import Language
a, b = Language.from_regex("a"), Language.from_regex("b")
print(a + b, (a + b).star(), a.plus(), (a + b).reverse())
