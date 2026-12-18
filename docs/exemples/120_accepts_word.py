r"""Exemple 120 : accepts(word)

Sortie attendue :

    True False
"""

from automata_extensions import Regex
r = Regex("(a|b)*abb")
print(r.accepts("babb"), r.accepts("abba"))
