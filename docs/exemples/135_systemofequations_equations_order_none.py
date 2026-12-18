r"""Exemple 135 : SystemOfEquations(equations, order=None)

Sortie attendue :

    X = a·X + b·Y
    Y = b·Y + ε
"""

from automata_extensions import SystemOfEquations
S = SystemOfEquations({'X': ({'X': 'a', 'Y': 'b'}, '∅'), 'Y': ({'Y': 'b'}, 'ε')})
print(S)
