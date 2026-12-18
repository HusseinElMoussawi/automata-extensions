r"""Exemple 40 : remove_epsilon()

Sortie attendue :

    False True
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3, 4}, input_symbols={'a', 'b'},
                transitions={0: {'': {1}, 'a': {0}, 'b': {0}}, 1: {'a': {2}},
                             2: {'b': {3}}, 3: {'b': {4}}},
                initial_state=0, final_states={4})   # (a|b)*abb, avec une ε-transition
R = N.remove_epsilon()
print(any(a == '' for _, a, _ in R.edges()), R.language_equals(N))
