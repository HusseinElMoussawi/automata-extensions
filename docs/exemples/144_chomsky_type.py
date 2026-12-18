r"""Exemple 144 : chomsky_type()

Sortie attendue :

    3
    2
    1
"""

from automata_extensions.grammar import Grammar
for text in ["S -> aS | b", "S -> aSb | ε", "S -> aSBC | aBC\nCB -> BC\naB -> ab\nbB -> bb\nbC -> bc\ncC -> cc"]:
    print(Grammar.from_string(text).chomsky_type())
