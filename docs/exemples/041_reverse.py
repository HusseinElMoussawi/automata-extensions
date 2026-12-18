r"""Exemple 41 : reverse()

Sortie attendue :

    True True False
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
R = A.reverse()
print(R.accepts('aba'), R.accepts('ba'), R.accepts('ab'))
