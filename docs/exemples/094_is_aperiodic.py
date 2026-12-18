r"""Exemple 94 : is_aperiodic()

Sortie attendue :

    (ab)* True
    (aa)* False
"""

from automata_extensions import Regex
for e in ['(ab)*', '(aa)*']:
    print(e, Regex(e).to_dfa().syntactic_monoid().is_aperiodic())
