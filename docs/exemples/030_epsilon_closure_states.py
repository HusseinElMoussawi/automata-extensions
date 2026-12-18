r"""Exemple 30 : epsilon_closure(states)

Sortie attendue :

    [0, 1] [0, 1, 3]
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3, 4}, input_symbols={'a', 'b'},
                transitions={0: {'': {1}, 'a': {0}, 'b': {0}}, 1: {'a': {2}},
                             2: {'b': {3}}, 3: {'b': {4}}},
                initial_state=0, final_states={4})   # (a|b)*abb, avec une ε-transition
print(sorted(N.epsilon_closure(0)), sorted(N.epsilon_closure({0, 3})))
