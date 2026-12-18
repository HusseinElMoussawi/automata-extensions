r"""Exemple 36 : with_alphabet(symbols)

Sortie attendue :

    ['a', 'b', 'c'] False
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
B = A.with_alphabet({'c'})
print(sorted(B.input_symbols), B.accepts('abc'))
