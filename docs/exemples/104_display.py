r"""Exemple 104 : display()

Sortie attendue :

    True
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
# Dans un notebook : A.display()  (ou simplement « A » en fin de cellule)
print(callable(A.display))
