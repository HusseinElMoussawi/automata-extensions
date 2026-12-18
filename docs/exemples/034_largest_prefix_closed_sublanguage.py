r"""Exemple 34 : largest_prefix_closed_sublanguage()

Sortie attendue :

    True
    ε
"""

from automata_extensions import Regex, Language
A = Regex('a*|a*ba*').to_dfa()          # mots ayant au plus un b
P = A.largest_prefix_closed_sublanguage()
print(Language.from_automaton(P) == Language.from_automaton(A))
B = Regex('(ab)*').to_dfa()
print(B.largest_prefix_closed_sublanguage().to_regex())   # seul ε a tous ses préfixes dans L
