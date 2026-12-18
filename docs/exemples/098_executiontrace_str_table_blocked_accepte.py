r"""Exemple 98 : ExecutionTrace (str, table, blocked, accepted)

Sortie attendue :

    True False ['q0', 'q1', 'q2']
    | étape | lu | reste | configuration |
    |---|---|---|---|
    | 0 | — | ab | q0 |
    | 1 | a | b | q1 |
    | 2 | b | ε | q2 |
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
t = A.run('ab')
print(t.accepted, t.blocked, t.states())
print(t.table())
