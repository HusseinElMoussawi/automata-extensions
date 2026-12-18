r"""Exemple 61 : language_subset(other)

Sortie attendue :

    True False
"""

from automata_extensions import Regex
A, B = Regex('ab*').to_dfa(), Regex('a(a|b)*').to_dfa()
print(A.language_subset(B), B.language_subset(A))
