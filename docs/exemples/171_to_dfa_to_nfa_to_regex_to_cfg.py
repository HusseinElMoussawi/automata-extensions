r"""Exemple 171 : to_dfa / to_nfa / to_regex / to_cfg

Sortie attendue :

    3 ExtendedNFA (ab)*
    S → aA | ε
    A → bS
"""

from automata_extensions import Language
L = Language.from_regex("(ab)*")
print(len(L.to_dfa().states), type(L.to_nfa()).__name__, L.to_regex())
print(L.to_cfg())
