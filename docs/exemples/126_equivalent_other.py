r"""Exemple 126 : equivalent(other)

Sortie attendue :

    True False
"""

from automata_extensions import Regex
print(Regex("a(ba)*").equivalent("(ab)*a"), Regex("a*").equivalent("a+"))
