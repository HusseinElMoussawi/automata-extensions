r"""Exemple 64 : distinguishing_word(other)

Sortie attendue :

    'a' None
"""

from automata_extensions import Regex
A, B = Regex('(ab)*').to_dfa(), Regex('(a|b)*').to_dfa()
print(repr(A.distinguishing_word(B)), A.distinguishing_word(A.minimize()))
