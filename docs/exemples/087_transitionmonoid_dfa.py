r"""Exemple 87 : TransitionMonoid(dfa)

Sortie attendue :

    2 ['', 'a']
"""

from automata_extensions import Regex, TransitionMonoid
m = TransitionMonoid(Regex('(aa)*').to_dfa().minimize())
print(len(m), list(m))
