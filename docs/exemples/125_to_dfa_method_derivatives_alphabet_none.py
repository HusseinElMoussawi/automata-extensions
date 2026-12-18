r"""Exemple 125 : to_dfa(method='derivatives', alphabet=None)

Sortie attendue :

                    | a            | b           
    ----------------+--------------+-------------
     * ((a|b)*abb)? | (a|b)*abb|bb | (a|b)*abb   
    →  (a|b)*abb    | (a|b)*abb|bb | (a|b)*abb   
       (a|b)*abb|b  | (a|b)*abb|bb | ((a|b)*abb)?
       (a|b)*abb|bb | (a|b)*abb|bb | (a|b)*abb|b 
    4
"""

from automata_extensions import Regex
print(Regex("(a|b)*abb").to_dfa().transition_table())
print(len(Regex("(a|b)*abb").to_dfa("positions").states))
