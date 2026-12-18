r"""Exemple 127 : from_library(text)

Sortie attendue :

    abb*
"""

from automata_extensions import Regex
print(Regex.from_library("a()b+"))
