r"""Exemple 161 : RegularGrammar.from_automaton(automaton)

Sortie attendue :

    S → aA
    A → bB
    B → aB | ε
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
from automata_extensions.grammar import RegularGrammar
print(RegularGrammar.from_automaton(A))
