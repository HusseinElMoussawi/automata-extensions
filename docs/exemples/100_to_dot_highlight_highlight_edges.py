r"""Exemple 100 : to_dot(highlight=(), highlight_edges=(), ...)

Sortie attendue :

    digraph automaton {
      rankdir=LR;
      node [fontname="Helvetica", fontsize=14];
      edge [fontname="Helvetica", fontsize=13, arrowsize=0.8];
      __start [shape=point, width=0.08, label=""];
      n0 [label="q0", shape=circle];
      n1 [label="q1", shape=circle];
      n2 [label="q2", shape=doublecircle];
      __start -> n0;
      n0 -> n1 [label="a"];
      n1 -> n2 [label="b"];
      n2 -> n2 [label="a"];
    }
"""

from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})
print(A.to_dot())
