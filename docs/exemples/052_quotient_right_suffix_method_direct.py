r"""Exemple 52 : quotient_right(suffix, method='direct')

Sortie attendue :

    (a|b)*a (a|b)*a
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3}, input_symbols={'a', 'b'},
                transitions={0: {'a': {0, 1}, 'b': {0}}, 1: {'b': {2}}, 2: {'b': {3}}},
                initial_state=0, final_states={3})   # (a|b)*abb
Q = N.quotient_right('bb')                # L (bb)⁻¹ = (a|b)*a
print(Q.to_regex(), N.quotient_right('bb', method='reverse').to_regex())
