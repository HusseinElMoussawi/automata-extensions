r"""Exemple 130 : nullable / derivative / alphabet / size

Sortie attendue :

    False a*b ['a', 'b'] 4
"""

from automata_extensions.regex import ast, parse
n = parse("a*b")
print(ast.nullable(n), ast.derivative(n, 'a'), sorted(ast.alphabet(n)), ast.size(n))
