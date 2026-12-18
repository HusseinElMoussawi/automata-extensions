r"""Exemple 53 : normalized()

Sortie attendue :

    i ['f'] [('i', '', 'q0'), ('q0', 'a', 'q1')]
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
Nz = A.normalized()
print(Nz.initial_state, sorted(Nz.final_states), Nz.edges()[:2])
