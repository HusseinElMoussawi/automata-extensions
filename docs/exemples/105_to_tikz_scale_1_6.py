r"""Exemple 105 : to_tikz(scale=1.6)

Sortie attendue :

    \begin{tikzpicture}[>={Stealth[round]}, shorten >=1pt, auto,
        every state/.style={minimum size=8mm, inner sep=1pt},
        initial text=, every edge/.append style={font=\small}]
      \node[state, initial] (n0) at (1.46, 0.59) {$q_{0}$};
      \node[state] (n1) at (3.47, 0.59) {$q_{1}$};
      \node[state, accepting] (n2) at (5.57, 0.59) {$q_{2}$};
      \path[->]
        (n0) edge node {a} (n1)
        (n1) edge node {b} (n2)
        (n2) edge [loop above] node {a} ()
      ;
    \end{tikzpicture}
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
print(A.to_tikz())
