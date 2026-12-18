r"""Exemple 132 : positions(node, augmented=False)

Sortie attendue :

    {1: 'a', 2: 'b'} False {1} {1, 2} {1: {2}, 2: {2}}
"""

from automata_extensions.regex import ast, parse
symbols, nul, first, last, follow = ast.positions(parse("ab*"))
print(symbols, nul, set(first), set(last), {p: set(f) for p, f in follow.items()})
