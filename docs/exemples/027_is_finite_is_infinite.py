r"""Exemple 27 : is_finite() / is_infinite()

Sortie attendue :

    True True
"""

from automata_extensions import Regex
print(Regex('ab|ba').to_dfa().is_finite(), Regex('ab*').to_dfa().is_infinite())
