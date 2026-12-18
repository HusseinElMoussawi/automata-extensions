r"""Exemple 110 : to_library_string()

Sortie attendue :

    a?b True
"""

from automata_extensions import Regex
from automata.fa.nfa import NFA
s = Regex("(a|ε)b").to_library_string()
print(s, NFA.from_regex(s).accepts_input('b'))
