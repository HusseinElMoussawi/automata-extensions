r"""Exemple 44 : union(other, method=None)

Sortie attendue :

    ExtendedDFA ExtendedNFA True False
"""

from automata_extensions import Regex
A, B = Regex('a*').to_dfa(alphabet='ab'), Regex('b*').to_dfa(alphabet='ab')
U = A.union(B)                       # produit (deux DFA) ; aussi A | B
V = A.union(B, method='epsilon')     # nouvel état initial + ε
print(type(U).__name__, type(V).__name__, U.accepts('bbb'), V.accepts('ab'))
