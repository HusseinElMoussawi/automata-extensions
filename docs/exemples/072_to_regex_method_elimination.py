r"""Exemple 72 : to_regex(method='elimination')

Sortie attendue :

    elimination (a|b)*abb
    arden (a|b)*abb
    library (a|b)*abb
"""

from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3, 4}, input_symbols={'a', 'b'},
                transitions={0: {'': {1}, 'a': {0}, 'b': {0}}, 1: {'a': {2}},
                             2: {'b': {3}}, 3: {'b': {4}}},
                initial_state=0, final_states={4})   # (a|b)*abb, avec une ε-transition
for m in ['elimination', 'arden', 'library']:
    print(m, N.to_regex(m))
