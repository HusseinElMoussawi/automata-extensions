r"""Exemple 76 : from_grammar(grammar)

Sortie attendue :

    True
"""

from automata_extensions.fa import ExtendedNFA
from automata_extensions.grammar import RegularGrammar
G = RegularGrammar.from_string("S -> aS | b")
print(ExtendedNFA.from_grammar(G).accepts('aab'))
