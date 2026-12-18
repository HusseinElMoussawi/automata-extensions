r"""Exemple 68 : to_nfa()

Sortie attendue :

    ExtendedNFA True
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
print(type(A.to_nfa()).__name__, A.to_nfa().accepts('ab'))
