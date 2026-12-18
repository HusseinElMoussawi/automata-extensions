r"""Exemple 3 : ExtendedGNFA

Sortie attendue :

    ExtendedGNFA aba*
    5 5
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
G = A.to_gnfa()                     # GNFA étendu
print(type(G).__name__, G.to_regex())
print(len(G.states), len(G.accessible_states()))   # algorithmes de graphe disponibles
