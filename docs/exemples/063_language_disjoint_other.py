r"""Exemple 63 : language_disjoint(other)

Sortie attendue :

    True
"""

from automata_extensions import Regex
print(Regex('a+').to_dfa().language_disjoint(Regex('b+').to_dfa()))
