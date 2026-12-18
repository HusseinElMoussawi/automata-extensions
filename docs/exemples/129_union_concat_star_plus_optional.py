r"""Exemple 129 : union / concat / star / plus / optional

Sortie attendue :

    a|b ab a* aa* b? ∅
"""

from automata_extensions.regex import ast
a, b = ast.Symbol('a'), ast.Symbol('b')
print(ast.union(a, b, a), ast.concat(a, ast.EPSILON, b), ast.star(ast.star(a)),
      ast.plus(a), ast.optional(b), ast.concat(a, ast.EMPTY))
