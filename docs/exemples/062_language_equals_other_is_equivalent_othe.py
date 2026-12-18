r"""Exemple 62 : language_equals(other) / is_equivalent(other)

Sortie attendue :

    True True
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3}, input_symbols={'a', 'b'},
                transitions={0: {'a': {0, 1}, 'b': {0}}, 1: {'b': {2}}, 2: {'b': {3}}},
                initial_state=0, final_states={3})   # (a|b)*abb
D = N.determinize()
print(N.language_equals(D), D.is_equivalent(D.minimize()))
