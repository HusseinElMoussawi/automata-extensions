r"""Exemple 115 : simplify()

Sortie attendue :

    (a|b)*(a|b|ε) -> (a|b)*
    ε|aa* -> a*
    (a*b*)* -> (a|b)*
    xa|xb -> x(a|b)
"""

from automata_extensions import Regex
for e in ["(a|b)*(a|b|ε)", "ε|aa*", "(a*b*)*", "xa|xb"]:
    print(e, '->', Regex(e).simplify())
