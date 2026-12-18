r"""Exemple 95 : accepting_elements()

Sortie attendue :

    ['']
"""

from automata_extensions import Regex
print(Regex('(aa)*').to_dfa().syntactic_monoid().accepting_elements())
