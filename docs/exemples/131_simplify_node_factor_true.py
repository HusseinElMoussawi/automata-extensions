r"""Exemple 131 : simplify(node, factor=True)

Sortie attendue :

    a(b|c) ab|ac
"""

from automata_extensions.regex import ast, parse
print(ast.simplify(parse("ab|ac")), ast.simplify(parse("ab|ac"), factor=False))
