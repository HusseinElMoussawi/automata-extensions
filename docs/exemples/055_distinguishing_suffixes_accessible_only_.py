r"""Exemple 55 : distinguishing_suffixes(accessible_only=True)

Sortie attendue :

    ['A', 'B'] 'bb'
    ['A', 'D'] 'b'
    ['A', 'E'] ''
    ['B', 'C'] 'bb'
"""

from automata_extensions.fa import ExtendedDFA
B = ExtendedDFA(states={'A', 'B', 'C', 'D', 'E'}, input_symbols={'a', 'b'},
                transitions={'A': {'a': 'B', 'b': 'C'}, 'B': {'a': 'B', 'b': 'D'},
                             'C': {'a': 'B', 'b': 'C'}, 'D': {'a': 'B', 'b': 'E'},
                             'E': {'a': 'B', 'b': 'C'}},
                initial_state='A', final_states={'E'})   # A et C sont équivalents
for pair, w in sorted(B.distinguishing_suffixes().items(), key=lambda kv: sorted(kv[0]))[:4]:
    print(sorted(pair), repr(w))
