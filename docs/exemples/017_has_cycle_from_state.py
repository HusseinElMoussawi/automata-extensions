r"""Exemple 17 : has_cycle_from(state)

Sortie attendue :

    True False True
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3}, input_symbols={'a'},
                transitions={0: {'a': {1}}, 2: {'a': {3}}, 3: {'a': {2}}},
                initial_state=0, final_states={1})
print(N.has_cycle(), N.has_cycle_from(0), N.has_cycle_from(2))
