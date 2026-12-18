r"""Exemple 86 : syntactic_monoid()

Sortie attendue :

    élément | q0 q1 q2
    ------------------
          ε | q0 q1 q2
          a | q1 q2 q2
          b | q2 q0 q2
         aa | q2 q2 q2
         ab | q0 q2 q2
         ba | q2 q1 q2
"""

from automata_extensions import Regex
m = Regex('(ab)*').to_dfa().syntactic_monoid()
print(m)
