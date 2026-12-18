r"""Exemple 139 : tokenize(text)

Sortie attendue :

    ('a', 'S', 'b') ('A1', 'b', "A'") ()
"""

from automata_extensions.grammar import tokenize
print(tokenize("aSb"), tokenize("A1 b A'"), tokenize("ε"))
