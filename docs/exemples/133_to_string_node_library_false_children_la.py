r"""Exemple 133 : to_string(node, library=False) / children / label / iter_nodes

Sortie attendue :

    a?b a?b ['·', '|', 'a', 'ε', 'b']
"""

from automata_extensions.regex import ast, parse
n = parse("(a|ε)b")
print(ast.to_string(n), ast.to_string(n, library=True), [ast.label(x) for x in ast.iter_nodes(n)])
