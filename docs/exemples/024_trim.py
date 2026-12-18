r"""Exemple 24 : trim()

Sortie attendue :

    ['q0', 'q1'] True
    ['q0', 'q1', 'q2', 'q3']
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2', 'q3'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1', 'b': 'q2'}, 'q1': {'a': 'q1', 'b': 'q1'},
                             'q2': {'a': 'q2', 'b': 'q2'}, 'q3': {'a': 'q0', 'b': 'q1'}},
                initial_state='q0', final_states={'q1'})   # q2 puits, q3 inaccessible
T = A.trim()
print(sorted(T.states), T.is_trim())
print(sorted(A.states))          # A n'est pas modifié
