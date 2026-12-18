"""Équations rationnelles : lemme d'Arden et systèmes d'équations
(algorithmes 54, 57, 58).

**Lemme d'Arden.** Soient A et B deux langages avec ε ∉ A. L'équation
``X = A·X + B`` admet une unique solution : ``X = A*·B``. (Si ε ∈ A, ``A*·B``
reste la *plus petite* solution, qui est celle qui nous intéresse pour les
automates.)

**Système associé à un automate.** À chaque état ``q`` on associe le langage
``X_q`` des mots qui mènent de ``q`` à un état final :
``X_q = Σ_{q --a--> p} a·X_p  (+ ε si q est final)``.
Le langage de l'automate est ``X_{q0}``. On résout par élimination de
variables (substitution + lemme d'Arden), comme une élimination de Gauss.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from automata_extensions._utils import format_state, sorted_states
from automata_extensions.regex import ast
from automata_extensions.regex.regex import Regex


def arden(a, b) -> Regex:
    """Solution de ``X = A·X + B`` par le lemme d'Arden : ``X = A*·B``.

    Parameters
    ----------
    a, b : str ou Regex
        Coefficient de ``X`` et terme constant.

    Returns
    -------
    Regex
        ``A*B`` (simplifiée). Si ε ∈ A, c'est la plus petite solution.

    Complexity
    ----------
    O(|A| + |B|).

    Examples
    --------
    >>> str(arden("a", "b"))
    'a*b'
    """
    a_node, b_node = Regex(a).node, Regex(b).node
    return Regex(ast.simplify(ast.concat(ast.star(a_node), b_node)))


class SystemOfEquations:
    """Système d'équations rationnelles linéaires à droite.

    Chaque équation est de la forme ``X = Σ c_Y · Y + B`` où les ``c_Y`` et
    ``B`` sont des expressions rationnelles (le coefficient est à **gauche**
    de la variable).

    Parameters
    ----------
    equations : dict
        ``{X: ({Y: coefficient, ...}, constante)}`` ; coefficients et
        constantes sont des ``str`` ou des :class:`Regex`.
    order : sequence, optional
        Ordre d'affichage des variables.

    Examples
    --------
    >>> s = SystemOfEquations({'X': ({'X': 'a', 'Y': 'b'}, '∅'),
    ...                        'Y': ({'Y': 'b'}, 'ε')})
    >>> str(s.solve()['X'])
    'a*bb*'
    """

    def __init__(self, equations: Dict[str, Tuple[Dict[str, Any], Any]],
                 order: Optional[Sequence[str]] = None) -> None:
        self.equations: Dict[str, Tuple[Dict[str, ast.Node], ast.Node]] = {}
        for x, (coeffs, const) in equations.items():
            self.equations[x] = (
                {y: Regex(c).node for y, c in coeffs.items()},
                Regex(const).node,
            )
        self.variables: List[str] = list(order) if order else sorted(self.equations)
        for x in self.equations:
            for y in self.equations[x][0]:
                if y not in self.equations:
                    raise ValueError(f"variable {y!r} sans équation")

    @classmethod
    def from_automaton(cls, automaton) -> "SystemOfEquations":
        """Système ``X_q = Σ a·X_p + (ε si q final)`` d'un automate fini.

        Les transitions ε donnent des termes ``ε·X_p``. Les variables sont
        nommées ``X_<état>``.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        names = {q: "X_" + format_state(q) for q in automaton.states}
        eqs: Dict[str, Tuple[Dict[str, Any], Any]] = {}
        for q in automaton.states:
            const = ast.EPSILON if q in automaton.final_states else ast.EMPTY
            eqs[names[q]] = ({}, const)
        for p, a, q in automaton.edges():
            coeffs = eqs[names[p]][0]
            sym = ast.EPSILON if a == "" else ast.Symbol(a)
            coeffs[names[q]] = ast.union(coeffs.get(names[q], ast.EMPTY), sym)
        order = [names[q] for q in automaton.bfs()]
        order += [names[q] for q in sorted_states(automaton.states) if names[q] not in order]
        system = cls({x: (c, Regex(k)) for x, (c, k) in eqs.items()}, order)
        system.initial = names[automaton.initial_state]
        return system

    # ------------------------------------------------------------------
    def _format(self, x: str, coeffs: Dict[str, ast.Node], const: ast.Node) -> str:
        terms = []
        for y in self.variables:
            if y in coeffs and not isinstance(coeffs[y], ast.Empty):
                c = coeffs[y]
                if isinstance(c, ast.Epsilon):
                    terms.append(y)
                else:
                    s = ast.to_string(c)
                    if isinstance(c, ast.Union) and ast._prec(c) < 2:
                        s = f"({s})"
                    terms.append(f"{s}·{y}")
        if not isinstance(const, ast.Empty) or not terms:
            terms.append(ast.to_string(const))
        return f"{x} = " + " + ".join(terms)

    def __str__(self) -> str:
        return "\n".join(self._format(x, *self.equations[x]) for x in self.variables)

    def __repr__(self) -> str:
        return f"SystemOfEquations(\n{self}\n)"

    # ------------------------------------------------------------------
    def solve(self, order: Optional[Sequence[str]] = None, steps: Optional[List[str]] = None
              ) -> Dict[str, Regex]:
        """Résout le système par élimination des variables.

        Pour chaque variable ``X`` (dans l'ordre ``order``, par défaut l'ordre
        inverse du parcours en largeur, la variable initiale en dernier) :

        1. si ``X`` apparaît dans sa propre équation ``X = A·X + R``, on
           applique Arden : ``X = A*·R`` ;
        2. on substitue cette expression de ``X`` dans toutes les autres
           équations.

        Une fois toutes les variables éliminées, on remonte (substitution
        arrière) pour obtenir la solution de chaque variable.

        Parameters
        ----------
        order : sequence, optional
            Ordre d'élimination.
        steps : list, optional
            Si une liste est fournie, on y ajoute le détail des étapes (texte),
            utile pour une démonstration pas à pas.

        Returns
        -------
        dict
            ``{variable: Regex}``.

        Complexity
        ----------
        O(n³) opérations sur les expressions pour n variables (comme Gauss) ;
        les expressions peuvent grossir exponentiellement.
        """
        order = list(order) if order else list(reversed(self.variables))
        if sorted(order) != sorted(self.equations):
            raise ValueError("l'ordre doit contenir chaque variable une fois")
        eqs = {x: (dict(c), k) for x, (c, k) in self.equations.items()}
        if steps is not None:
            steps.append("Système initial :\n" + str(self))
        eliminated: List[str] = []
        for x in order:
            coeffs, const = eqs[x]
            a = coeffs.pop(x, ast.EMPTY)
            if not isinstance(a, ast.Empty):
                a_star = ast.star(a)
                coeffs = {y: ast.simplify(ast.concat(a_star, c)) for y, c in coeffs.items()}
                const = ast.simplify(ast.concat(a_star, const))
                if steps is not None:
                    steps.append(f"Arden sur {x} (A = {ast.to_string(a)}) : "
                                 + self._format(x, coeffs, const))
            eqs[x] = (coeffs, const)
            for z in eqs:
                if z == x or z in eliminated:
                    continue
                zc, zk = eqs[z]
                if x not in zc:
                    continue
                c = zc.pop(x)
                for y, cy in coeffs.items():
                    zc[y] = ast.simplify(ast.union(zc.get(y, ast.EMPTY), ast.concat(c, cy)))
                zk = ast.simplify(ast.union(zk, ast.concat(c, const)))
                eqs[z] = (zc, zk)
                if steps is not None:
                    steps.append(f"Substitution de {x} dans {z} : " + self._format(z, zc, zk))
            eliminated.append(x)
        solution: Dict[str, ast.Node] = {}
        for x in reversed(order):
            coeffs, const = eqs[x]
            terms = [ast.concat(c, solution[y]) for y, c in coeffs.items()]
            solution[x] = ast.simplify(ast.union(const, *terms))
            if steps is not None:
                steps.append(f"Solution : {x} = {ast.to_string(solution[x])}")
        return {x: Regex(n) for x, n in solution.items()}

    def solve_for(self, variable: Optional[str] = None, **kwargs) -> Regex:
        """Solution d'une seule variable (par défaut la variable initiale si
        le système provient d'un automate)."""
        variable = variable or getattr(self, "initial", self.variables[0])
        return self.solve(**kwargs)[variable]
