r"""Exemple 48 : concatenate(other)

Sortie attendue :

    True False
"""

from automata_extensions import Regex
C = Regex('a*').to_dfa().concatenate(Regex('b').to_dfa())
print(C.accepts('aab'), C.accepts('ba'))
