r"""Exemple 96 : run(word)

Sortie attendue :

    q0 --a--> q1 --b--> q2 --a--> q2  ⇒ accepté
    q0 --a--> q1 --b--> q2 --b--> ⊥  ⇒ rejeté (blocage)
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
print(A.run('aba'))
print(A.run('abb'))
