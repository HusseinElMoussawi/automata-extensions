r"""Exemple 137 : solve(order=None, steps=None)

Sortie attendue :

    {'X': Regex('a*bb*'), 'Y': Regex('b*')}
    Système initial :
    X = a·X + b·Y
    Y = b·Y + ε
    Arden sur Y (A = b) : Y = b*
    Substitution de Y dans X : X = a·X + bb*
    Arden sur X (A = a) : X = a*bb*
    Solution : X = a*bb*
    Solution : Y = b*
"""

from automata_extensions import SystemOfEquations
S = SystemOfEquations({'X': ({'X': 'a', 'Y': 'b'}, '∅'), 'Y': ({'Y': 'b'}, 'ε')})
steps = []
print(S.solve(steps=steps))
print("\n".join(steps))
