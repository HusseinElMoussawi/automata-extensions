r"""Exemple 118 : derivative(symbol)

Sortie attendue :

    (a|b)*abb|bb | (a|b)*abb
"""

from automata_extensions import Regex
r = Regex("(a|b)*abb")
print(r.derivative('a'), '|', r.derivative('b'))
