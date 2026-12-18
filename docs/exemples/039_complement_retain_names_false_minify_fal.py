r"""Exemple 39 : complement(*, retain_names=False, minify=False)

Sortie attendue :

    True False True True
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
C = A.complement()          # aussi accessible par ~A
print(C.accepts(''), C.accepts('ab'), C.accepts('abb'), (~A).accepts('abb'))
