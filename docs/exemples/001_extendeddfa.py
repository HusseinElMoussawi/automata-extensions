r"""Exemple 1 : ExtendedDFA

Sortie attendue :

    True
    True True False
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
print(A.allow_partial)            # déduit automatiquement : DFA partiel
print(A.accepts('aba'), A.accepts('ab'), A.accepts('b'))
