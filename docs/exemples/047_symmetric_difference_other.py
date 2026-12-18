r"""Exemple 47 : symmetric_difference(other)

Sortie attendue :

    ['a', 'c']
"""

from automata_extensions import Regex
X = Regex('a|b').to_dfa().symmetric_difference(Regex('b|c').to_dfa())
print([w for w in 'abc' if X.accepts(w)])
