r"""Exemple 78 : residual(word)

Sortie attendue :

    True False
"""

from automata_extensions import Regex
A = Regex('(a|b)*abb').to_dfa()
print(A.residual('ab').accepts('b'), A.residual('ab').accepts(''))
