r"""Exemple 123 : to_nfa()

Sortie attendue :

    12 True False
"""

from automata_extensions import Regex
T = Regex("a(b|c)*").to_nfa()
print(len(T.states), T.accepts("abcb"), T.accepts("b"))
