r"""Exemple 109 : Regex(expression)

Sortie attendue :

    a(b|c)* Regex('a(b|c)*') True
"""

from automata_extensions import Regex
r = Regex("a(b|c)*")
print(r, repr(r), Regex("b|a") == Regex("a|b"))
