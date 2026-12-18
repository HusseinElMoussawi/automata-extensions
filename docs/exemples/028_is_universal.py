r"""Exemple 28 : is_universal()

Sortie attendue :

    True False
"""

from automata_extensions import Regex
print(Regex('(a|b)*').to_dfa().is_universal(), Regex('a*').to_dfa(alphabet='ab').is_universal())
