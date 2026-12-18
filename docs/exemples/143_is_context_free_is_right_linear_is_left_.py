r"""Exemple 143 : is_context_free / is_right_linear / is_left_linear / is_regular / is_context_sensitive

Sortie attendue :

    True False True True True
"""

from automata_extensions.grammar import Grammar
G = Grammar.from_string("S -> Sa | b")
print(G.is_context_free(), G.is_right_linear(), G.is_left_linear(), G.is_regular(),
      G.is_context_sensitive())
