r"""Exemple 93 : is_commutative()

Sortie attendue :

    True False
"""

from automata_extensions import Regex
print(Regex('(aa)*').to_dfa().syntactic_monoid().is_commutative(),
      Regex('ab').to_dfa().syntactic_monoid().is_commutative())
