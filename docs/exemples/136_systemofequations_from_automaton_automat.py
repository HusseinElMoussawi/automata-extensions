r"""Exemple 136 : SystemOfEquations.from_automaton(automaton)

Sortie attendue :

    X_0 = b·X_0 + a·X_1 + ε
    X_1 = b·X_1 + a·X_2
    X_2 = a·X_0 + b·X_2
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1, 2}, input_symbols={'a', 'b'},
                transitions={0: {'a': 1, 'b': 0}, 1: {'a': 2, 'b': 1}, 2: {'a': 0, 'b': 2}},
                initial_state=0, final_states={0})   # nombre de a multiple de 3
from automata_extensions import SystemOfEquations
print(SystemOfEquations.from_automaton(A))
