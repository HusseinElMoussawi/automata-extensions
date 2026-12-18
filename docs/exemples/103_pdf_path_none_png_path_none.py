r"""Exemple 103 : pdf(path=None) / png(path=None)

Sortie attendue :

    b'%PDF-' b'\x89PNG'
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
print(A.pdf('automate.pdf')[:5], A.png('automate.png')[:4])
