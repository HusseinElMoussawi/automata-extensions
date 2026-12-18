r"""Exemple 178 : ExtendedDPDA / ExtendedNPDA

Sortie attendue :

    True False
"""

from automata_extensions import ExtendedDPDA
P = ExtendedDPDA(states={'q0', 'q1', 'q2', 'q3'}, input_symbols={'a', 'b'}, stack_symbols={'0', '1'},
                 transitions={'q0': {'a': {'0': ('q1', ('1', '0'))}},
                              'q1': {'a': {'1': ('q1', ('1', '1'))}, 'b': {'1': ('q2', '')}},
                              'q2': {'b': {'1': ('q2', '')}, '': {'0': ('q3', ('0',))}}},
                 initial_state='q0', initial_stack_symbol='0', final_states={'q3'},
                 acceptance_mode='final_state')    # a^n b^n, n ≥ 1
print(P.accepts_input('aabb'), P.accepts_input('aab'))
