r"""Exemple 75 : to_left_grammar()

Sortie attendue :

    Z → B
    A → Sa
    B → Ab | Ba
    S → ε
    True True
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
G = A.to_left_grammar()
print(G)
print(G.is_left_linear(), G.to_nfa().language_equals(A))
