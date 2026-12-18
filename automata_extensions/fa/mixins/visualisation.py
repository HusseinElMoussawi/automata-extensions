"""Visualisation : export DOT, SVG, PDF, PNG, TikZ/LaTeX (algorithmes 40, 41).

Hiérarchie (toutes les sorties reposent sur :meth:`to_dot`, sans duplication) ::

    to_dot()  ->  graph()  ->  svg() / pdf() / png()
              ->  to_tikz() ->  latex()

Le rendu SVG/PDF/PNG utilise le programme ``dot`` de Graphviz (via le paquet
Python ``graphviz`` s'il est installé, sinon par appel direct). L'export TikZ
utilise Graphviz uniquement pour **placer** les états, puis écrit lui-même le
code LaTeX ; sans Graphviz, il se rabat sur une disposition en cercle.

Contrairement à ``show_diagram`` d'automata-lib, ce module ne dépend pas de
``pygraphviz`` (difficile à installer sous Windows).
"""

from __future__ import annotations

import math
import re
import shutil
import subprocess
from collections import defaultdict
from typing import Any, Dict, Iterable, List, Optional, Tuple

from automata_extensions._utils import format_state, format_symbol, sorted_states


def render_dot(dot: str, fmt: str = "svg", path: Optional[str] = None,
               engine: str = "dot"):
    """Rend une description DOT avec Graphviz.

    Parameters
    ----------
    dot : str
    fmt : {'svg', 'pdf', 'png', 'plain', ...}
    path : str, optional
        Si donné, le résultat est aussi écrit dans ce fichier.

    Returns
    -------
    str (formats texte : svg, plain, dot) ou bytes (pdf, png).

    Raises
    ------
    RuntimeError
        Si l'exécutable ``dot`` de Graphviz est introuvable.
    """
    exe = shutil.which(engine)
    if exe is None:
        raise RuntimeError(
            "Graphviz est introuvable : installez-le (https://graphviz.org/download/) "
            "et ajoutez son dossier bin au PATH."
        )
    out = subprocess.run([exe, f"-T{fmt}"], input=dot.encode("utf-8"),
                         capture_output=True, check=True).stdout
    if path is not None:
        with open(path, "wb") as fh:
            fh.write(out)
    if fmt in ("svg", "plain", "dot", "xdot", "json"):
        return out.decode("utf-8")
    return out


def _dot_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def _latex_state(name: str) -> str:
    """``q0`` -> ``$q_{0}$`` ; autres noms en mode texte échappé."""
    m = re.fullmatch(r"([A-Za-z]+)(\d+)", name)
    if m:
        return f"${m.group(1)}_{{{m.group(2)}}}$"
    escaped = (name.replace("\\", "\\textbackslash{}").replace("{", "\\{")
               .replace("}", "\\}").replace("_", "\\_").replace("#", "\\#")
               .replace("&", "\\&").replace("%", "\\%").replace("ε", "$\\varepsilon$")
               .replace("∅", "$\\emptyset$"))
    return escaped


def _latex_label(label: str) -> str:
    parts = [("$\\varepsilon$" if p == "ε" else p.replace("_", "\\_").replace("#", "\\#"))
             for p in label.split(",")]
    return ",".join(parts)


class VisualisationMixin:
    """Exports graphiques des automates finis."""

    __slots__ = ()

    def _node_ids(self) -> Dict[Any, str]:
        return {q: f"n{i}" for i, q in enumerate(sorted_states(self.states))}

    def _grouped_edges(self) -> Dict[Tuple[Any, Any], List[str]]:
        grouped: Dict[Tuple[Any, Any], List[str]] = defaultdict(list)
        for p, a, q in self.edges():
            grouped[(p, q)].append(format_symbol(a))
        return {k: sorted(v) for k, v in grouped.items()}

    # ------------------------------------------------------------------
    # 40. DOT
    # ------------------------------------------------------------------
    def to_dot(self, highlight: Iterable[Any] = (), highlight_edges: Iterable[Tuple] = (),
               title: Optional[str] = None, rankdir: str = "LR") -> str:
        """Description Graphviz (langage DOT) de l'automate.

        États finaux en double cercle, flèche entrante pour l'état initial,
        une seule flèche par couple d'états (étiquettes regroupées : ``a,b``).

        Parameters
        ----------
        highlight : iterable
            États à colorer (utilisé par l'animation).
        highlight_edges : iterable of (p, a, q)
            Transitions à colorer.
        title : str, optional
            Titre affiché sous le graphe.
        rankdir : {'LR', 'TB'}
            Orientation.

        Complexity
        ----------
        O(|Q| + |E|).

        Examples
        --------
        >>> print(dfa.to_dot())   # doctest: +SKIP
        digraph automaton { ... }
        """
        ids = self._node_ids()
        highlight = set(highlight)
        hl_pairs = {(p, q) for p, _a, q in highlight_edges}
        lines = [
            "digraph automaton {",
            f"  rankdir={rankdir};",
            '  node [fontname="Helvetica", fontsize=14];',
            '  edge [fontname="Helvetica", fontsize=13, arrowsize=0.8];',
            '  __start [shape=point, width=0.08, label=""];',
        ]
        if title:
            lines.append(f'  label="{_dot_escape(title)}"; labelloc=b; fontname="Helvetica";')
        for q in sorted_states(self.states):
            shape = "doublecircle" if q in self.final_states else "circle"
            style = ', style=filled, fillcolor="#ffd54f"' if q in highlight else ""
            lines.append(f'  {ids[q]} [label="{_dot_escape(format_state(q))}", '
                         f"shape={shape}{style}];")
        lines.append(f"  __start -> {ids[self.initial_state]};")
        for (p, q), labels in sorted(self._grouped_edges().items(),
                                     key=lambda kv: (ids[kv[0][0]], ids[kv[0][1]])):
            style = ', color="#e65100", penwidth=2.2, fontcolor="#e65100"' \
                if (p, q) in hl_pairs else ""
            lines.append(f'  {ids[p]} -> {ids[q]} [label="{_dot_escape(",".join(labels))}"'
                         f"{style}];")
        lines.append("}")
        return "\n".join(lines)

    def graph(self, **kwargs):
        """Objet ``graphviz.Source`` (affichable dans Jupyter, exportable).

        Nécessite le paquet Python ``graphviz``.
        """
        import graphviz

        return graphviz.Source(self.to_dot(**kwargs))

    # ------------------------------------------------------------------
    # 41. SVG / PDF / PNG
    # ------------------------------------------------------------------
    def svg(self, path: Optional[str] = None, **kwargs) -> str:
        """Image SVG (texte). Écrite dans ``path`` si donné.

        Complexity
        ----------
        Celle de Graphviz (rapide pour quelques dizaines d'états).
        """
        return render_dot(self.to_dot(**kwargs), "svg", path)

    def pdf(self, path: Optional[str] = None, **kwargs) -> bytes:
        """Document PDF (octets). Écrit dans ``path`` si donné."""
        return render_dot(self.to_dot(**kwargs), "pdf", path)

    def png(self, path: Optional[str] = None, **kwargs) -> bytes:
        """Image PNG (octets). Écrite dans ``path`` si donné."""
        return render_dot(self.to_dot(**kwargs), "png", path)

    def _repr_mimebundle_(self, *args, **kwargs):
        """Affichage automatique dans Jupyter (SVG), sans pygraphviz."""
        try:
            return {"image/svg+xml": self.svg()}
        except Exception:  # Graphviz absent : affichage texte
            return {"text/plain": repr(self)}

    def display(self, **kwargs):
        """Affiche l'automate dans un notebook Jupyter."""
        from IPython.display import SVG, display

        display(SVG(self.svg(**kwargs)))

    # ------------------------------------------------------------------
    # 41. TikZ / LaTeX
    # ------------------------------------------------------------------
    def _layout(self, scale: float) -> Dict[Any, Tuple[float, float]]:
        """Positions des états : Graphviz (``dot -Tplain``) ou cercle."""
        ids = self._node_ids()
        try:
            plain = render_dot(self.to_dot(), "plain")
            pos = {}
            back = {v: k for k, v in ids.items()}
            for line in plain.splitlines():
                parts = line.split()
                if parts and parts[0] == "node" and parts[1] in back:
                    pos[back[parts[1]]] = (float(parts[2]) * scale, float(parts[3]) * scale)
            if len(pos) == len(ids):
                return pos
        except Exception:
            pass
        states = sorted_states(self.states)
        n = len(states)
        radius = max(1.5, 0.6 * n) * scale
        return {q: (radius * math.cos(2 * math.pi * k / n),
                    radius * math.sin(2 * math.pi * k / n)) for k, q in enumerate(states)}

    def to_tikz(self, scale: float = 1.6) -> str:
        """Code TikZ (bibliothèque ``automata``) de l'automate.

        Les positions viennent de Graphviz si disponible. Les boucles sont
        dessinées au-dessus, les arcs dans les deux sens sont courbés.

        Returns
        -------
        str
            Un environnement ``tikzpicture`` à inclure dans un document qui
            charge ``\\usetikzlibrary{automata, positioning, arrows.meta}``.

        Complexity
        ----------
        O(|Q| + |E|) (plus Graphviz pour la disposition).
        """
        ids = self._node_ids()
        pos = self._layout(scale)
        lines = [
            "\\begin{tikzpicture}[>={Stealth[round]}, shorten >=1pt, auto,",
            "    every state/.style={minimum size=8mm, inner sep=1pt},",
            "    initial text=, every edge/.append style={font=\\small}]",
        ]
        for q in sorted_states(self.states):
            opts = ["state"]
            if q == self.initial_state:
                opts.append("initial")
            if q in self.final_states:
                opts.append("accepting")
            x, y = pos[q]
            lines.append(f"  \\node[{', '.join(opts)}] ({ids[q]}) at ({x:.2f}, {y:.2f}) "
                         f"{{{_latex_state(format_state(q))}}};")
        grouped = self._grouped_edges()
        lines.append("  \\path[->]")
        order = sorted(grouped.items(), key=lambda kv: (ids[kv[0][0]], ids[kv[0][1]]))
        for (p, q), labels in order:
            lab = _latex_label(",".join(labels))
            if p == q:
                lines.append(f"    ({ids[p]}) edge [loop above] node {{{lab}}} ()")
            elif (q, p) in grouped:
                lines.append(f"    ({ids[p]}) edge [bend left=20] node {{{lab}}} ({ids[q]})")
            else:
                lines.append(f"    ({ids[p]}) edge node {{{lab}}} ({ids[q]})")
        lines.append("  ;")
        lines.append("\\end{tikzpicture}")
        return "\n".join(lines)

    def latex(self, path: Optional[str] = None) -> str:
        """Document LaTeX autonome (classe ``standalone``) contenant le TikZ.

        Compilable directement avec ``pdflatex``.
        """
        doc = "\n".join([
            "\\documentclass[tikz, border=4pt]{standalone}",
            "\\usepackage[utf8]{inputenc}",
            "\\usepackage{amssymb}",
            "\\usetikzlibrary{automata, positioning, arrows.meta}",
            "\\begin{document}",
            self.to_tikz(),
            "\\end{document}",
            "",
        ])
        if path is not None:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(doc)
        return doc

    # ------------------------------------------------------------------
    # Table de transitions
    # ------------------------------------------------------------------
    def transition_table(self) -> str:
        """Table de transitions en texte (→ état initial, * état final).

        Pour un NFA, les cases contiennent des ensembles ; la colonne ``ε``
        n'apparaît que s'il existe des transitions ε.

        Examples
        --------
        >>> print(dfa.transition_table())   # doctest: +SKIP
               |  a |  b
        → q0   | q1 | q0
        * q1   | q1 | q0
        """
        symbols = sorted(self.input_symbols)
        delta: Dict[Tuple[Any, str], List[Any]] = defaultdict(list)
        for p, a, q in self.edges():
            delta[(p, a)].append(q)
        if any(a == "" for _p, a, _q in self.edges()):
            symbols = symbols + [""]
        deterministic = self._is_dfa()

        def cell(p, a):
            targets = delta.get((p, a), [])
            if deterministic:
                return format_state(targets[0]) if targets else "—"
            return "{" + ",".join(format_state(q) for q in sorted_states(targets)) + "}" \
                if targets else "∅"

        rows = []
        for q in sorted_states(self.states):
            mark = ("→" if q == self.initial_state else " ") + \
                ("*" if q in self.final_states else " ")
            rows.append([f"{mark} {format_state(q)}"] + [cell(q, a) for a in symbols])
        header = [""] + [format_symbol(a) for a in symbols]
        widths = [max(len(r[i]) for r in rows + [header]) for i in range(len(header))]
        fmt = lambda r: " | ".join(c.ljust(w) for c, w in zip(r, widths))  # noqa: E731
        separator = "-+-".join("-" * w for w in widths)
        return "\n".join([fmt(header), separator] + [fmt(r) for r in rows])
