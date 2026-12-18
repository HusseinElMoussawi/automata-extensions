"""Simulateur détaillé : traces d'exécution et animation HTML (algorithme 16).

``dfa.run("abba")`` retourne un objet :class:`ExecutionTrace` dont
l'affichage ressemble à ::

    q0 --a--> q1 --b--> q4 --b--> q2 --a--> q2  ⇒ accepté

Pour un NFA, chaque configuration est l'**ensemble** des états actifs
(clos par ε-transitions).
"""

from __future__ import annotations

import html
import json
from typing import Any, List, Optional, Tuple

from automata_extensions._utils import format_state, format_word


class ExecutionTrace:
    """Résultat d'une exécution pas à pas.

    Attributes
    ----------
    word : str
        Mot lu.
    configurations : list
        Configuration après chaque symbole (la première est la configuration
        initiale). Un état pour un DFA, un ``frozenset`` pour un NFA.
        ``None`` (DFA) ou ``frozenset()`` (NFA) signale un blocage.
    accepted : bool
    deterministic : bool
    """

    def __init__(self, word: str, configurations: List[Any], accepted: bool,
                 deterministic: bool) -> None:
        self.word = word
        self.configurations = configurations
        self.accepted = accepted
        self.deterministic = deterministic

    @property
    def blocked(self) -> bool:
        """Vrai si l'automate s'est bloqué avant la fin du mot."""
        last = self.configurations[-1]
        return last is None or last == frozenset()

    def states(self) -> List[Any]:
        """Configurations successives (alias lisible)."""
        return list(self.configurations)

    def _fmt(self, config) -> str:
        if config is None:
            return "⊥"
        return format_state(config)

    def __str__(self) -> str:
        parts = [self._fmt(self.configurations[0])]
        for a, c in zip(self.word, self.configurations[1:]):
            parts.append(f"--{a}--> {self._fmt(c)}")
        verdict = "accepté" if self.accepted else ("rejeté (blocage)" if self.blocked
                                                   else "rejeté")
        return " ".join(parts) + f"  ⇒ {verdict}"

    def __repr__(self) -> str:
        return f"ExecutionTrace({str(self)!r})"

    def table(self) -> str:
        """Tableau Markdown : étape, symbole lu, reste du mot, configuration."""
        rows = ["| étape | lu | reste | configuration |", "|---|---|---|---|"]
        for i, c in enumerate(self.configurations):
            read = self.word[i - 1] if i else "—"
            rest = format_word(self.word[i:])
            rows.append(f"| {i} | {read} | {rest} | {self._fmt(c)} |")
        return "\n".join(rows)


class SimulationMixin:
    """Exécution pas à pas et animation HTML."""

    __slots__ = ()

    def trace(self, word: str) -> List[Any]:
        """Suite des configurations lors de la lecture de ``word``.

        DFA : liste d'états (``None`` après un blocage). NFA : liste
        d'ensembles d'états actifs (ε-fermés).

        Complexity
        ----------
        O(|w|) pour un DFA, O(|w| · (|Q| + |E|)) pour un NFA.
        """
        return self.run(word).configurations

    def run(self, word: str) -> ExecutionTrace:
        """Exécute l'automate sur ``word`` et retourne la trace détaillée.

        Examples
        --------
        >>> print(dfa.run("ab"))   # doctest: +SKIP
        q0 --a--> q1 --b--> q2  ⇒ accepté
        """
        self._require_finite_automaton("run")
        delta = self._delta()
        if self._is_dfa():
            configs: List[Any] = [self.initial_state]
            current = self.initial_state
            for a in word:
                if current is not None:
                    nxt = delta.get((current, a))
                    current = next(iter(nxt)) if nxt else None
                configs.append(current)
            accepted = current is not None and current in self.final_states
            return ExecutionTrace(word, configs, accepted, True)
        current_set = self.epsilon_closure(self.initial_state)
        configs = [current_set]
        for a in word:
            current_set = self._step(current_set, a, delta) if current_set else frozenset()
            configs.append(current_set)
        accepted = bool(current_set & frozenset(self.final_states))
        return ExecutionTrace(word, configs, accepted, False)

    def animate(self, word: str, path: Optional[str] = None, delay_ms: int = 900) -> str:
        """Animation HTML autonome de la lecture de ``word``.

        Une image SVG par étape (états actifs en jaune, dernière transition
        empruntée en orange), boutons ◀ ▶ et lecture automatique. Le fichier
        s'ouvre dans n'importe quel navigateur (aucune dépendance en ligne).

        Parameters
        ----------
        word : str
        path : str, optional
            Fichier HTML à écrire.
        delay_ms : int
            Durée d'une étape en lecture automatique.

        Returns
        -------
        str
            Le code HTML.
        """
        trace = self.run(word)
        frames: List[str] = []
        captions: List[str] = []
        previous: Any = None
        for i, config in enumerate(trace.configurations):
            if config is None:
                active = set()
            elif isinstance(config, frozenset) and not self._is_dfa():
                active = set(config)
            else:
                active = {config}
            edges: List[Tuple[Any, str, Any]] = []
            if i > 0 and previous is not None:
                a = word[i - 1]
                prev_set = previous if isinstance(previous, frozenset) and not self._is_dfa() \
                    else {previous}
                edges = [(p, b, q) for p, b, q in self.edges()
                         if p in prev_set and b == a and q in active]
            frames.append(self.svg(highlight=active, highlight_edges=edges))
            read = word[:i]
            rest = word[i:]
            captions.append(
                f"<span class='read'>{html.escape(read)}</span>"
                f"<span class='rest'>{html.escape(rest) if rest else ''}</span>"
                f" &nbsp; — étape {i}/{len(word)} — configuration : "
                f"<b>{html.escape(trace._fmt(config))}</b>")
            previous = config
        verdict = "accepté ✅" if trace.accepted else "rejeté ❌"
        captions[-1] += f" &nbsp; <b>⇒ {verdict}</b>"
        doc = _ANIMATION_TEMPLATE.replace("__FRAMES__", json.dumps(frames, ensure_ascii=False)) \
            .replace("__CAPTIONS__", json.dumps(captions, ensure_ascii=False)) \
            .replace("__DELAY__", str(int(delay_ms))) \
            .replace("__WORD__", html.escape(format_word(word)))
        if path is not None:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(doc)
        return doc


_ANIMATION_TEMPLATE = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>Exécution sur « __WORD__ »</title>
<style>
 body{font-family:system-ui,Helvetica,Arial,sans-serif;margin:24px;color:#222}
 #stage{border:1px solid #ddd;border-radius:8px;padding:12px;min-height:200px}
 #stage svg{max-width:100%;height:auto}
 .read{color:#e65100;font-weight:bold;font-family:monospace;font-size:1.3em}
 .rest{color:#555;font-family:monospace;font-size:1.3em}
 button{font-size:1em;padding:6px 14px;margin-right:6px;border-radius:6px;
        border:1px solid #bbb;background:#f7f7f7;cursor:pointer}
 #caption{margin:12px 0;font-size:1.05em}
</style></head><body>
<h2>Exécution de l'automate sur le mot « __WORD__ »</h2>
<div>
 <button onclick="go(0)">⏮</button><button onclick="go(i-1)">◀</button>
 <button onclick="go(i+1)">▶</button><button onclick="go(frames.length-1)">⏭</button>
 <button id="play" onclick="toggle()">▶ lecture</button>
</div>
<div id="caption"></div>
<div id="stage"></div>
<script>
const frames = __FRAMES__;
const captions = __CAPTIONS__;
let i = 0, timer = null;
function go(k){ i = Math.max(0, Math.min(frames.length-1, k));
  document.getElementById('stage').innerHTML = frames[i];
  document.getElementById('caption').innerHTML = captions[i]; }
function toggle(){ const b = document.getElementById('play');
  if (timer){ clearInterval(timer); timer = null; b.textContent='▶ lecture'; return; }
  if (i >= frames.length-1) go(0);
  b.textContent='⏸ pause';
  timer = setInterval(()=>{ if (i >= frames.length-1){ toggle(); return; } go(i+1); }, __DELAY__); }
go(0);
</script></body></html>
"""
