r"""Exemple 99 : animate(word, path=None, delay_ms=900)

Sortie attendue :

    4 images ; fichier animation.html écrit
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
html = A.animate('aba', path='animation.html')
print(html.count('<svg'), 'images ; fichier animation.html écrit')
