r"""Exemple 70 : state_elimination(order=None)

Sortie attendue :

    None {('0', '0'): 'b', ('0', '1'): 'a', ('0', 'f'): 'ε', ('1', '1'): 'b', ('1', '2'): 'a', ('2', '0'): 'a', ('2', '2'): 'b', ('i', '0'): 'ε'}
    1 {('0', '0'): 'b', ('0', '2'): 'ab*a', ('0', 'f'): 'ε', ('2', '0'): 'a', ('2', '2'): 'b', ('i', '0'): 'ε'}
    2 {('0', '0'): 'ab*ab*a|b', ('0', 'f'): 'ε', ('i', '0'): 'ε'}
    0 {('i', 'f'): '(ab*ab*a|b)*'}
    (ab*ab*a|b)*
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1, 2}, input_symbols={'a', 'b'},
                transitions={0: {'a': 1, 'b': 0}, 1: {'a': 2, 'b': 1}, 2: {'a': 0, 'b': 2}},
                initial_state=0, final_states={0})   # nombre de a multiple de 3
regex, steps = A.state_elimination()
for s in steps:
    print(s['eliminated'], s['edges'])
print(regex)
