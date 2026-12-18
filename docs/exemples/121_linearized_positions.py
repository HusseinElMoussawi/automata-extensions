r"""Exemple 121 : linearized() / positions()

Sortie attendue :

    (a1|b2)*a3b4b5 {1: 'a', 2: 'b', 3: 'a', 4: 'b', 5: 'b'}
"""

from automata_extensions import Regex
r = Regex("(a|b)*abb")
print(r.linearized(), r.positions())
