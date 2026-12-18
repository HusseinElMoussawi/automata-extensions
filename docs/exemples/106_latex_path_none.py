r"""Exemple 106 : latex(path=None)

Sortie attendue :

    \documentclass[tikz, border=4pt]{standalone}
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
doc = A.latex('automate.tex')      # puis : pdflatex automate.tex
print(doc.splitlines()[0])
