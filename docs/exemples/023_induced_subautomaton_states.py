r"""Exemple 23 : induced_subautomaton(states)

Sortie attendue :

    ['q0', 'q2'] True
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2', 'q3'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1', 'b': 'q2'}, 'q1': {'a': 'q1', 'b': 'q1'},
                             'q2': {'a': 'q2', 'b': 'q2'}, 'q3': {'a': 'q0', 'b': 'q1'}},
                initial_state='q0', final_states={'q1'})   # q2 puits, q3 inaccessible
S = A.induced_subautomaton({'q0', 'q2'})
print(sorted(S.states), S.is_empty())
