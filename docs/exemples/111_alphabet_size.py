r"""Exemple 111 : alphabet() / size()

Sortie attendue :

    ['a', 'b', 'c'] 6
"""

from automata_extensions import Regex
r = Regex("a(b|c)*")
print(sorted(r.alphabet()), r.size())
