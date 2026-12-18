r"""Exemple 180 : trace_str(word)

Sortie attendue :

      0 : (q0, ab, Z)
      1 : (q, ab, SZ)
      2 : (q, ab, Z)  (q, ab, aSbZ)
      3 : (f, ab, ε)  (q, b, SbZ)
      4 : (q, b, aSbbZ)  (q, b, bZ)
      5 : (q, ε, Z)
      6 : (f, ε, ε)
    => ab accepté
"""

from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")
print(G.to_pda().trace_str("ab"))
