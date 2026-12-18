r"""Exemple 43 : product(other, mode='intersection')

Sortie attendue :

    6 True False
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1, 2}, input_symbols={'a', 'b'},
                transitions={0: {'a': 1, 'b': 0}, 1: {'a': 2, 'b': 1}, 2: {'a': 0, 'b': 2}},
                initial_state=0, final_states={0})   # nombre de a multiple de 3
from automata_extensions import Regex
P = A.product(Regex('(a|b)*b').to_dfa(), 'intersection')
print(len(P.states), P.accepts('aaab'), P.accepts('aab'))
