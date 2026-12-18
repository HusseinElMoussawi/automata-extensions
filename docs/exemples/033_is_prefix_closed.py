r"""Exemple 33 : is_prefix_closed()

Sortie attendue :

    True False
"""

from automata_extensions import Regex
print(Regex('a*').to_dfa(alphabet='ab').is_prefix_closed(), Regex('a*b').to_dfa().is_prefix_closed())
