r"""Exemple 50 : plus()

Sortie attendue :

    False True
"""

from automata_extensions import Regex
P = Regex('ab').to_dfa().plus()
print(P.accepts(''), P.accepts('abab'))
