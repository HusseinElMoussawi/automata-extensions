"""Conversions entre représentations (algorithmes 39, 52, 53, 54).

* ``to_dfa`` / ``to_nfa`` / ``to_gnfa`` : changement de classe d'automate ;
* ``state_elimination`` / ``to_regex`` : automate → expression rationnelle,
  par élimination des états ou par résolution d'un système d'équations
  (lemme d'Arden) ;
* ``to_equations`` : système d'équations associé à l'automate.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from automata_extensions._utils import format_state, sorted_states
from automata_extensions.fa import _build


class ConversionsMixin:
    """DFA ↔ NFA ↔ GNFA, automate → expression rationnelle."""

    __slots__ = ()

    # ------------------------------------------------------------------
    # 52. Changements de type
    # ------------------------------------------------------------------
    def to_dfa(self):
        """DFA équivalent.

        * ``ExtendedDFA`` : copie ;
        * NFA déjà déterministe : même automate (mêmes noms d'états) en DFA ;
        * sinon : :meth:`determinize` (construction des sous-ensembles).

        Complexity
        ----------
        O(|Q| + |E|), ou exponentielle si une déterminisation est nécessaire.
        """
        self._require_finite_automaton("to_dfa")
        if self._is_dfa():
            return _build.build_dfa(self.states, self.input_symbols, self.edges(),
                                    self.initial_state, self.final_states)
        if self.is_deterministic():
            return _build.build_dfa(self.states, self.input_symbols, self.edges(),
                                    self.initial_state, self.final_states)
        return self.determinize()

    def to_nfa(self):
        """Même automate vu comme un ``ExtendedNFA`` (mêmes états).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        self._require_finite_automaton("to_nfa")
        return _build.build_nfa(self.states, self.input_symbols, self.edges(),
                                self.initial_state, self.final_states)

    def to_gnfa(self):
        """GNFA d'automata-lib (simple *wrapper* sur ``GNFA.from_dfa`` /
        ``GNFA.from_nfa``), en version étendue."""
        gnfa_cls = _build.gnfa_class()
        if self._is_dfa():
            return gnfa_cls.from_dfa(self)
        return gnfa_cls.from_nfa(self)

    # ------------------------------------------------------------------
    # 39 / 53. Élimination des états
    # ------------------------------------------------------------------
    def state_elimination(self, order: Optional[Sequence[Any]] = None
                          ) -> Tuple[Any, List[Dict[str, Any]]]:
        """Méthode d'élimination des états sur l'ε-AFN normalisé.

        On part de :meth:`normalized` (initial ``i`` sans arc entrant, final
        ``f`` sans arc sortant) dont les arcs sont étiquetés par des
        expressions. Éliminer un état ``q`` revient à remplacer, pour tous
        ``p`` et ``r`` :

            ``R(p, r)  ←  R(p, r) | R(p, q) · R(q, q)* · R(q, r)``

        Quand il ne reste que ``i`` et ``f``, l'étiquette ``R(i, f)`` est une
        expression du langage.

        Parameters
        ----------
        order : sequence, optional
            Ordre d'élimination des états d'origine (par défaut : d'abord les
            états qui ont le moins de couples prédécesseur × successeur, ce
            qui limite la taille des expressions).

        Returns
        -------
        (Regex, steps)
            ``steps`` est la liste des étapes ; chacune contient l'état
            éliminé et les arcs restants ``{(p, r): 'expression'}``.

        Complexity
        ----------
        O(|Q|³) opérations sur les expressions (qui peuvent grossir
        exponentiellement).
        """
        from automata_extensions.regex import ast
        from automata_extensions.regex.regex import Regex

        norm = self.normalized()
        i, f = norm.initial_state, next(iter(norm.final_states))
        label: Dict[Tuple[Any, Any], Any] = {}
        for p, a, q in norm.edges():
            sym = ast.EPSILON if a == "" else ast.Symbol(a)
            label[(p, q)] = ast.union(label.get((p, q), ast.EMPTY), sym)
        remaining = set(norm.states) - {i, f}

        def snapshot() -> Dict[Tuple[Any, Any], str]:
            return {(format_state(p), format_state(q)): ast.to_string(r)
                    for (p, q), r in sorted(label.items(),
                                            key=lambda kv: (format_state(kv[0][0]),
                                                            format_state(kv[0][1])))}

        steps: List[Dict[str, Any]] = [{"eliminated": None, "edges": snapshot()}]
        todo = list(order) if order is not None else None
        while remaining:
            if todo:
                q = todo.pop(0)
                if q not in remaining:
                    raise ValueError(f"état {q!r} inconnu ou déjà éliminé")
            else:
                def cost(s):
                    ins = sum(1 for (p, r) in label if r == s and p != s)
                    outs = sum(1 for (p, r) in label if p == s and r != s)
                    return (ins * outs, format_state(s))
                q = min(sorted_states(remaining), key=cost)
            loop = label.pop((q, q), ast.EMPTY)
            loop_star = ast.star(loop)
            preds = [(p, r) for (p, r) in label if r == q]
            succs = [(p, r) for (p, r) in label if p == q]
            for (p, _q) in preds:
                for (_q2, r) in succs:
                    path = ast.concat(label[(p, q)], loop_star, label[(q, r)])
                    label[(p, r)] = ast.simplify(ast.union(label.get((p, r), ast.EMPTY), path))
            for key in preds + succs:
                label.pop(key, None)
            remaining.discard(q)
            steps.append({"eliminated": format_state(q), "edges": snapshot()})
        return Regex(ast.simplify(label.get((i, f), ast.EMPTY))), steps

    # ------------------------------------------------------------------
    # 54. Système d'équations (lemme d'Arden)
    # ------------------------------------------------------------------
    def to_equations(self):
        """Système d'équations rationnelles associé à l'automate.

        ``X_q = Σ_{q --a--> p} a·X_p (+ ε si q est final)``.

        Returns
        -------
        SystemOfEquations
        """
        from automata_extensions.regex.arden import SystemOfEquations

        self._require_finite_automaton("to_equations")
        return SystemOfEquations.from_automaton(self)

    def to_regex(self, method: str = "elimination"):
        """Expression rationnelle du langage reconnu.

        Parameters
        ----------
        method : {'elimination', 'arden', 'library'}
            * ``'elimination'`` : élimination des états (algorithme 53) ;
            * ``'arden'`` : résolution du système d'équations par le lemme
              d'Arden (algorithme 54) ;
            * ``'library'`` : algorithme de Kleene d'automata-lib
              (``GNFA.to_regex``), proposé comme référence.

        Returns
        -------
        Regex (objet de :mod:`automata_extensions.regex`), simplifiée.
        Utiliser ``str(...)`` ou ``.to_library_string()`` pour une chaîne.

        Complexity
        ----------
        O(|Q|³) opérations sur les expressions.
        """
        from automata_extensions.regex.regex import Regex

        if method == "elimination":
            return self.state_elimination()[0]
        if method == "arden":
            return self.to_equations().solve_for().simplify()
        if method == "library":
            from automata.fa.gnfa import GNFA

            text = GNFA.to_regex(self.to_gnfa())  # None si le langage est vide
            return Regex("∅" if text is None else text).simplify()
        raise ValueError(f"méthode inconnue : {method!r}")
