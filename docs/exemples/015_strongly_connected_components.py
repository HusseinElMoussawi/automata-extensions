r"""Exemple 15 : strongly_connected_components()

Sortie attendue :

    [['C', 'D'], ['A', 'B']]
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={'A', 'B', 'C', 'D'}, input_symbols={'a', 'b'},
                transitions={'A': {'a': {'B'}}, 'B': {'a': {'A'}, 'b': {'C'}},
                             'C': {'b': {'D'}}, 'D': {'a': {'C'}}},
                initial_state='A', final_states={'D'})
print([sorted(c) for c in N.strongly_connected_components()])
