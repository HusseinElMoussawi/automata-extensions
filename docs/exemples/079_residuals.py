r"""Exemple 79 : residuals()

Sortie attendue :

    ['', 'a', 'ab', 'abb']
"""

from automata_extensions import Regex
print(list(Regex('(a|b)*abb').to_dfa().residuals()))
