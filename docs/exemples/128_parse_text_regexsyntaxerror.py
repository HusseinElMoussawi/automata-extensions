r"""Exemple 128 : parse(text) / RegexSyntaxError

Sortie attendue :

    a|b
    erreur : parenthèse fermante manquante
"""

from automata_extensions.regex import parse, RegexSyntaxError
print(parse("a|b"))
try:
    parse("(a")
except RegexSyntaxError as e:
    print("erreur :", e)
