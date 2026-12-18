r"""Exemple 85 : transition_monoid()

Sortie attendue :

    3 ['', 'a', 'aa']
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1, 2}, input_symbols={'a', 'b'},
                transitions={0: {'a': 1, 'b': 0}, 1: {'a': 2, 'b': 1}, 2: {'a': 0, 'b': 2}},
                initial_state=0, final_states={0})   # nombre de a multiple de 3
m = A.transition_monoid()
print(len(m), list(m.elements))
