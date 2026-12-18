r"""Exemple 46 : difference(other)

Sortie attendue :

    False True
"""

from automata_extensions import Regex
D = Regex('a*').to_dfa().difference(Regex('aa').to_dfa())
print(D.accepts('aa'), D.accepts('aaa'))
