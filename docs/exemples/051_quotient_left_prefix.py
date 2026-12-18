r"""Exemple 51 : quotient_left(prefix)

Sortie attendue :

    ba* True
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
Q = A.quotient_left('a')                  # a⁻¹L = b a*
print(Q.to_regex(), A.quotient_left('b').is_empty())
