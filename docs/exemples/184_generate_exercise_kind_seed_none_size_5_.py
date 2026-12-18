r"""Exemple 184 : generate_exercise(kind, seed=None, size=5) / Exercise

Sortie attendue :

    Les deux automates sont-ils équivalents ?
    A :
          | a  | b 
    ------+----+---
    →  q0 | q2 | q1
     * q1 | q3 | q4
       q2 | q4 | q3
     * q3 | q2 | q4
       q4 | q1 | q2
    B :
          | a  | b 
    ------+----+---
    →  p0 | p1 | p1
     * p1 | p2 | p3
     * p2 | p3 | p4
       p3 | p3 | p4
       p4 | p0 | p3
    Corrigé : non équivalents, contre-exemple : « a »
"""

from automata_extensions import generate_exercise
ex = generate_exercise("equivalence", seed=2)
print(ex.statement)
print("Corrigé :", ex.solution_text)
