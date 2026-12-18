r"""Exemple 113 : ast_dot()

Sortie attendue :

    digraph AST {
      node [shape=circle, fontname=Helvetica];
      n0 [label="·", shape=circle];
      n1 [label="a", shape=box];
      n0 -> n1;
      n2 [label="b", shape=box];
      n0 -> n2;
    }
"""

from automata_extensions import Regex
print(Regex("ab").ast_dot())
