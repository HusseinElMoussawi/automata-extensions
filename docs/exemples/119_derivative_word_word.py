r"""Exemple 119 : derivative_word(word)

Sortie attendue :

    ((a|b)*abb)?
"""

from automata_extensions import Regex
print(Regex("(a|b)*abb").derivative_word("abb"))
