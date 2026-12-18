r"""Exemple 114 : union / concat / star (opérateurs | et +)

Sortie attendue :

    (a|b)c* (ab)*
"""

from automata_extensions import Regex
r = (Regex("a") | "b") + Regex("c").star()
print(r, Regex("a").concat("b").star())
