r"""Exemple 175 : quotient_left / quotient_right

Sortie attendue :

    ['c', 'd'] ['ab']
"""

from automata_extensions import Language
L = Language.from_regex("abc|abd")
print(L.quotient_left("ab").enumerate(2), L.quotient_right("c").enumerate(3))
