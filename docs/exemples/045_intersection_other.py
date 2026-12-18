r"""Exemple 45 : intersection(other)

Sortie attendue :

    ab
"""

from automata_extensions import Regex
I = Regex('a*b').to_dfa().intersection(Regex('ab*').to_dfa())
print(I.to_regex())
