r"""Exemple 49 : kleene_star() / star()

Sortie attendue :

    True True False
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1}, input_symbols={'a', 'b'}, transitions={0: {'a': 0, 'b': 1}},
                initial_state=0, final_states={1})       # a*b
S = A.kleene_star()
print(S.accepts(''), S.accepts('abab'), S.accepts('a'))   # 'a' ne doit pas être accepté
