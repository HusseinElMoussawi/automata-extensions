r"""Exemple 4 : ExtendedFA.input_parameters

Sortie attendue :

    frozenset({0, 1})
    True
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1}, input_symbols={'a'}, transitions={0: {'a': 1}},
                initial_state=0, final_states={1})
print(A.input_parameters['states'])
print(A.copy().accepts('a'))   # copy() et repr() en dépendent
