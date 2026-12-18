r"""Exemple 116 : nullable()

Sortie attendue :

    True False
"""

from automata_extensions import Regex
print(Regex("a*b?").nullable(), Regex("a+").nullable())
