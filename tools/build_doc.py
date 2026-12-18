"""Construit la documentation PDF (docs/documentation.pdf) et les scripts
d'exemples (docs/exemples/*.py) à partir de docs/catalogue.py.

Chaque exemple est exécuté : sa sortie réelle est insérée dans le PDF.
Le texte descriptif de chaque fonction provient de sa docstring.

Usage : python tools/build_doc.py        (nécessite XeLaTeX et Graphviz)
"""

from __future__ import annotations

import contextlib
import importlib
import inspect
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pygments import highlight
from pygments.formatters import LatexFormatter
from pygments.lexers import PythonLexer

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(DOCS))

import automata_extensions  # noqa: E402
from catalogue import ALGORITHMS, SECTIONS  # noqa: E402

AUTHOR = os.environ.get("DOC_AUTHOR", "Hussein El Moussawi")

SECTION_HEADERS = {"Parameters": "Paramètres", "Returns": "Retour", "Raises": "Exceptions",
                   "Complexity": "Complexité", "References": "Référence",
                   "Examples": None, "Attributes": "Attributs", "Yields": "Retour"}


# ----------------------------------------------------------------------
# Docstrings -> LaTeX
# ----------------------------------------------------------------------
def tex_escape(text: str) -> str:
    repl = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
            "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
            "^": r"\textasciicircum{}", "∅": r"$\emptyset$"}
    return "".join(repl.get(c, c) for c in text)


def rst_inline(text: str) -> str:
    """Échappe le texte et convertit ``code``, :meth:`x`, *x*."""
    parts = re.split(r"(``.+?``|:\w+:`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("``") and part.endswith("``"):
            out.append(r"\texttt{" + tex_escape(part[2:-2]) + "}")
        elif re.match(r":\w+:`", part):
            out.append(r"\texttt{" + tex_escape(part.split("`")[1]) + "}")
        else:
            esc = tex_escape(part)
            esc = re.sub(r"\*\*([^*]+?)\*\*", r"\\textbf{\1}", esc)
            esc = re.sub(r"\*([^*\s][^*]*?)\*", r"\\emph{\1}", esc)
            out.append(esc)
    return "".join(out)


def split_docstring(doc: str):
    """Retourne (résumé, {section: lignes})."""
    lines = (doc or "").splitlines()
    summary, sections, current = [], {}, None
    i = 0
    while i < len(lines):
        line = lines[i]
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if line.strip() in SECTION_HEADERS and re.fullmatch(r"-{3,}", nxt.strip()):
            current = line.strip()
            sections[current] = []
            i += 2
            continue
        if current is None:
            summary.append(line)
        else:
            sections[current].append(line)
        i += 1
    return summary, sections


def paragraphs_to_tex(lines) -> str:
    """Paragraphes et listes à puces (``* item``) en LaTeX."""
    out, para, items, in_code = [], [], [], False
    code = []

    def flush_para():
        if para:
            out.append(rst_inline(" ".join(p.strip() for p in para)))
            para.clear()

    def flush_items():
        if items:
            out.append(r"\begin{itemize}[nosep]" + "".join(
                r"\item " + rst_inline(it) for it in items) + r"\end{itemize}")
            items.clear()

    for raw in lines:
        line = raw.rstrip()
        if line.endswith("::") and not in_code:
            para.append(line[:-1])
            flush_para()
            in_code = True
            continue
        if in_code:
            if line.strip() == "" and not code:
                continue
            if line.startswith("    ") or line.strip() == "":
                code.append(line)
                continue
            out.append(r"\begin{Verbatim}[fontsize=\small]" + "\n"
                       + "\n".join(c[4:] for c in code).rstrip() + "\n" + r"\end{Verbatim}")
            code, in_code = [], False
        stripped = line.strip()
        if not stripped:
            flush_para()
            flush_items()
            continue
        if stripped.startswith("* ") or stripped.startswith("- "):
            flush_para()
            items.append(stripped[2:])
            continue
        if items and line.startswith("  "):
            items[-1] += " " + stripped
            continue
        if stripped.startswith(">>>") or stripped.startswith("..."):
            continue
        if stripped.startswith("=====") or stripped.startswith("Usage"):
            continue
        flush_items()
        para.append(stripped)
    if code:
        out.append(r"\begin{Verbatim}[fontsize=\small]" + "\n"
                   + "\n".join(c[4:] for c in code).rstrip() + "\n" + r"\end{Verbatim}")
    flush_para()
    flush_items()
    return "\n\n".join(out)


def params_to_tex(lines) -> str:
    """Section numpydoc « nom : type » + description indentée."""
    entries, current = [], None
    for raw in lines:
        if not raw.strip():
            continue
        if not raw.startswith(" ") or (raw.startswith("    ") is False and ":" in raw):
            current = [raw.strip(), []]
            entries.append(current)
        elif current is not None:
            current[1].append(raw.strip())
    if not entries:
        return ""
    items = []
    for head, desc in entries:
        name, _, typ = head.partition(" : ")
        label = r"\texttt{" + tex_escape(name) + "}"
        if typ:
            label += " (" + rst_inline(typ) + ")"
        items.append(r"\item[" + label + "] " + rst_inline(" ".join(desc)))
    return r"\begin{description}[nosep, font=\normalfont, leftmargin=1.5em]" + "\n".join(items) \
        + r"\end{description}"


def returns_to_tex(lines) -> str:
    """Section « Returns » : ligne de type non indentée + description indentée."""
    chunks = []
    for raw in lines:
        if not raw.strip():
            continue
        if not raw.startswith(" "):
            chunks.append([raw.strip(), []])
        elif chunks:
            chunks[-1][1].append(raw.strip())
        else:
            chunks.append(["", [raw.strip()]])
    out = []
    for typ, desc in chunks:
        text = rst_inline(typ)
        if desc:
            text += (" — " if typ else "") + rst_inline(" ".join(desc))
        out.append(text)
    return " ; ".join(out)


def resolve(path: str):
    parts = path.split(".")
    for i in range(len(parts), 0, -1):
        try:
            obj = importlib.import_module(".".join(parts[:i]))
        except ImportError:
            continue
        for attr in parts[i:]:
            obj = inspect.getattr_static(obj, attr) if isinstance(obj, type) else getattr(obj, attr)
        return obj
    raise ImportError(path)


def doc_block(path: str) -> str:
    obj = resolve(path)
    if isinstance(obj, (staticmethod, classmethod)):
        obj = obj.__func__
    doc = inspect.getdoc(obj) or ""
    summary, sections = split_docstring(doc)
    parts = [paragraphs_to_tex(summary)]
    for key in ("Parameters", "Attributes", "Returns", "Yields", "Raises"):
        if key in sections:
            if key in ("Parameters", "Attributes"):
                body = params_to_tex(sections[key])
            elif key in ("Returns", "Yields"):
                body = returns_to_tex(sections[key])
            else:
                body = paragraphs_to_tex(sections[key])
            if body.strip():
                parts.append(r"\textbf{" + SECTION_HEADERS[key] + r".} " + body)
    if "Complexity" in sections:
        parts.append(r"\textbf{Complexité.} " + paragraphs_to_tex(sections["Complexity"]))
    if "References" in sections:
        parts.append(r"{\small\textbf{Référence.} " + paragraphs_to_tex(sections["References"]) + "}")
    return "\n\n".join(p for p in parts if p.strip())


# ----------------------------------------------------------------------
# Exécution des exemples
# ----------------------------------------------------------------------
def run_example(code: str, workdir: Path) -> str:
    buffer = io.StringIO()
    cwd = os.getcwd()
    os.chdir(workdir)
    try:
        with contextlib.redirect_stdout(buffer):
            exec(compile(code, "<exemple>", "exec"), {"__name__": "__main__"})
    finally:
        os.chdir(cwd)
    return buffer.getvalue().rstrip()


FORMATTER = LatexFormatter(style="friendly", commandprefix="PY",
                           verboptions="breaklines, breakanywhere, fontsize=\\small")


def code_block(code: str) -> str:
    return (r"\begin{codebox}" + "\n" + highlight(code, PythonLexer(), FORMATTER)
            + r"\end{codebox}")


def output_block(text: str) -> str:
    return (r"\begin{outbox}" + "\n" + r"\begin{Verbatim}[breaklines, breakanywhere, fontsize=\small]"
            + "\n" + text + "\n" + r"\end{Verbatim}" + "\n" + r"\end{outbox}")


def figure_tikz(code: str, workdir: Path, var: str = "A") -> str:
    ns: dict = {}
    cwd = os.getcwd()
    os.chdir(workdir)
    try:
        exec(compile(code, "<figure>", "exec"), ns)
    finally:
        os.chdir(cwd)
    for name in (var, "A", "N", "B"):  # pas de « or » : bool(DFA) appelle len()
        if name in ns:
            return ns[name].to_tikz(scale=1.25)
    raise KeyError(var)


# ----------------------------------------------------------------------
# Document
# ----------------------------------------------------------------------
PREAMBLE = r"""
\documentclass[11pt,a4paper]{article}
\usepackage{fontspec}
\usepackage{polyglossia}
\setdefaultlanguage{french}
\setmainfont{DejaVu Serif}[Scale=0.92]
\setsansfont{Fira Sans}
\setmonofont{DejaVu Sans Mono}[Scale=0.84]
\usepackage[margin=2.3cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{fvextra}
\usepackage[most]{tcolorbox}
\usepackage{tikz}
\usetikzlibrary{automata, positioning, arrows.meta, shapes.multipart}
\usepackage{tikz-qtree}
\usepackage{booktabs,longtable,array}
\usepackage{enumitem}
\usepackage{titlesec}
\usepackage{fancyhdr}
\usepackage[hidelinks]{hyperref}
\definecolor{accent}{HTML}{1F4E79}
\definecolor{codebg}{HTML}{F6F8FA}
\definecolor{outbg}{HTML}{FFFFFF}
\titleformat{\section}{\sffamily\Large\bfseries\color{accent}}{\thesection}{0.8em}{}
\titleformat{\subsection}{\sffamily\large\bfseries}{\thesubsection}{0.6em}{}
\titlespacing*{\subsection}{0pt}{2.6ex plus 1ex}{0.8ex}
\setcounter{tocdepth}{2}
\usepackage{tocloft}
\setlength{\cftsecnumwidth}{2.2em}
\setlength{\cftsubsecindent}{2.2em}
\setlength{\cftsubsecnumwidth}{3.2em}
\renewcommand{\cftsecfont}{\sffamily\bfseries}
\renewcommand{\cftsecpagefont}{\sffamily\bfseries}
\newtcolorbox{codebox}{enhanced, breakable, colback=codebg, colframe=accent!35,
  boxrule=0.4pt, arc=2pt, left=4pt, right=4pt, top=2pt, bottom=2pt,
  title={\sffamily\footnotesize Exemple}, fonttitle=\color{white}, colbacktitle=accent!80,
  attach boxed title to top left={xshift=6pt, yshift=-2pt}, boxed title style={arc=1pt}}
\newtcolorbox{outbox}{enhanced, breakable, colback=outbg, colframe=black!25,
  boxrule=0.4pt, arc=2pt, left=4pt, right=4pt, top=2pt, bottom=2pt, borderline west={2pt}{0pt}{accent!60},
  title={\sffamily\footnotesize Sortie}, fonttitle=\color{black!70}, colbacktitle=black!8,
  attach boxed title to top left={xshift=6pt, yshift=-2pt}, boxed title style={arc=1pt}}
\usepackage{microtype}
\setlength{\emergencystretch}{3em}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.55ex}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\sffamily\small automata-extensions — documentation}
\fancyhead[R]{\sffamily\small\nouppercase{\leftmark}}
\fancyfoot[C]{\sffamily\small\thepage}
\renewcommand{\headrulewidth}{0.3pt}
"""


def title_page() -> str:
    return rf"""
\begin{{titlepage}}
\centering
\vspace*{{3cm}}
{{\sffamily\Huge\bfseries\color{{accent}} automata-extensions\par}}
\vspace{{0.6cm}}
{{\sffamily\Large Extension pédagogique de la bibliothèque Python automata-lib\par}}
\vspace{{0.4cm}}
{{\large Documentation de référence — toutes les classes et fonctions,\\ avec un exemple exécutable pour chacune\par}}
\vspace{{2cm}}
\begin{{tikzpicture}}[>={{Stealth[round]}}, shorten >=1pt, auto, node distance=2.2cm, on grid,
    every state/.style={{minimum size=9mm, draw=accent, thick}}]
  \node[state, initial, initial text=] (q0) {{$q_0$}};
  \node[state] (q1) [right=of q0] {{$q_1$}};
  \node[state] (q2) [right=of q1] {{$q_2$}};
  \node[state, accepting] (q3) [right=of q2] {{$q_3$}};
  \path[->] (q0) edge [loop above] node {{b}} ()
            (q0) edge node {{a}} (q1) (q1) edge [loop above] node {{a}} ()
            (q1) edge node {{b}} (q2) (q2) edge node {{b}} (q3)
            (q2) edge [bend left=35] node {{a}} (q1)
            (q3) edge [bend left=40] node {{b}} (q0)
            (q3) edge [bend right=35, swap] node {{a}} (q1);
\end{{tikzpicture}}

{{\small DFA minimal de $(a|b)^*abb$\par}}
\vfill
{{\large {tex_escape(AUTHOR)}\par}}
\vspace{{0.3cm}}
{{\small Version {automata_extensions.__version__} — automata-lib {automata_extensions.AUTOMATA_LIB_VERSION} — Python $\geq$ 3.10 — Licence MIT\par}}
\vspace{{0.3cm}}
{{\small Bibliothèque d'origine : automata-lib, © Caleb Evans et contributeurs,
\texttt{{https://github.com/caleb531/automata}}\par}}
\end{{titlepage}}
"""


INTRODUCTION = r"""
\section{Présentation}

\textbf{automata-extensions} étend la bibliothèque Python
\href{https://github.com/caleb531/automata}{automata-lib} (version 9.2.0,
licence MIT) avec les algorithmes classiques de la théorie des langages : parcours
et analyse d'automates, transformations et opérations rationnelles,
minimisation, relations entre langages, expressions rationnelles (AST, dérivées de
Brzozowski, positions), lemme d'Arden, grammaires et arbres de dérivation,
objets algébriques (Myhill–Nerode, résiduels, morphismes, monoïde syntaxique),
visualisation (DOT, SVG, PDF, TikZ, animation HTML). Les \textbf{62 algorithmes}
du cahier des charges sont implémentés (tableau récapitulatif
section~\ref{sec:recap}).

La bibliothèque d'origine n'est \emph{jamais modifiée} : toutes les
fonctionnalités sont ajoutées par héritage multiple et mixins.

\subsection{Installation}

\begin{itemize}[nosep]
\item Python $\geq$ 3.10 (exigence d'automata-lib 9.2.0) ; testé avec Python 3.11 et 3.13.
\item Graphviz (programme \texttt{dot}) pour les images SVG/PDF/PNG et l'animation :
      \texttt{winget install Graphviz.Graphviz} (Windows), \texttt{brew install graphviz}
      (macOS), \texttt{sudo apt install graphviz} (Linux).
\end{itemize}
Récupérer le dépôt GitHub (bouton \emph{Code} ou \texttt{git clone}), puis, à sa racine :
\begin{Verbatim}[fontsize=\small]
python -m pip install -r requirements.txt
python -m pip install -e .
python -m pytest            # vérifie l'installation
\end{Verbatim}
Le paquet \texttt{pygraphviz} (extra \texttt{visual} d'automata-lib) n'est
\emph{pas} nécessaire : l'extension produit elle-même le DOT et appelle \texttt{dot}.

\subsection{Architecture}

\begin{center}
\begin{tikzpicture}[font=\sffamily\small,
  cls/.style={draw=accent, thick, rounded corners=2pt, fill=accent!6, inner sep=4pt, align=center, minimum width=26mm},
  lib/.style={draw=black!45, rounded corners=2pt, fill=black!4, inner sep=4pt, align=center, minimum width=18mm},
  inh/.style={-{Latex[open]}, thick}]
  \node[lib] (fa) at (0, 0) {FA};
  \node[lib] (dfa) at (-4.2, -1.9) {DFA};
  \node[lib] (nfa) at (-1.4, -1.9) {NFA};
  \node[lib] (gnfa) at (1.4, -1.9) {GNFA};
  \node[cls] (efa) at (5.2, -1.9) {ExtendedFA};
  \node[cls] (edfa) at (-4.2, -4.0) {ExtendedDFA};
  \node[cls] (enfa) at (-1.4, -4.0) {ExtendedNFA};
  \node[cls] (egnfa) at (1.4, -4.0) {ExtendedGNFA};
  \node[draw=accent!60, dashed, rounded corners=3pt, align=left, font=\sffamily\scriptsize, inner sep=5pt]
    (mix) at (5.2, 0.6) {ParcoursMixin \quad AnalyseMixin\\ TransformationsMixin\\ MinimisationMixin \quad RelationsMixin\\
      ConversionsMixin \quad GrammaireMixin\\ AlgebreMixin \quad SimulationMixin\\ VisualisationMixin};
  \node[font=\sffamily\scriptsize\itshape, black!60, above=1pt of fa] {automata-lib (non modifiée)};
  \node[font=\sffamily\scriptsize\itshape, accent, above=1pt of mix] {mixins (un fichier par famille)};
  \draw[inh] (dfa) -- (fa); \draw[inh] (nfa) -- (fa); \draw[inh] (gnfa) -- (fa);
  \draw[inh] (efa) -- (fa); \draw[inh, accent] (efa) -- (mix);
  \draw[inh] (edfa) -- (dfa); \draw[inh] (enfa) -- (nfa); \draw[inh] (egnfa) -- (gnfa);
  \draw[inh, accent] (edfa.south) |- ++(0,-0.5) -| (efa.south);
  \draw[accent, thick] (enfa.south) -- ++(0,-0.5);
  \draw[accent, thick] (egnfa.south) -- ++(0,-0.5);
\end{tikzpicture}
\end{center}

\begin{itemize}[nosep]
\item \texttt{automata\_extensions/fa/mixins/} : un fichier par famille d'algorithmes
      (règles de l'énoncé : pas de \texttt{\_\_init\_\_}, pas d'état,
      \texttt{\_\_slots\_\_ = ()}, suffixe \texttt{Mixin}) ;
\item \texttt{fa/base.py} : \texttt{ExtendedFA} assemble les mixins au-dessus de
      \texttt{FA} ; \texttt{ExtendedDFA}, \texttt{ExtendedNFA},
      \texttt{ExtendedGNFA} héritent de \texttt{ExtendedFA} \emph{et} de la classe
      d'automata-lib (les mixins passent avant dans l'ordre de résolution des
      méthodes) ;
\item 95\,\% des algorithmes sont écrits une seule fois, au niveau \texttt{ExtendedFA},
      sur une représentation commune « liste d'arcs » $(p, a, q)$ ;
\item \texttt{regex/} (AST, dérivées, positions, Arden), \texttt{grammar/}
      (grammaires, arbres), \texttt{language.py} (interface \texttt{Language}),
      \texttt{pda/} (traces des automates à pile), \texttt{exercises.py}.
\end{itemize}

\subsection{Conventions}

\begin{itemize}[nosep]
\item \textbf{Immuabilité} : aucune méthode ne modifie \texttt{self} ; une
      transformation renvoie un nouvel automate. Les appels se composent :
      \texttt{dfa.trim().minimize().to\_regex()}.
\item \textbf{Ensembles} : les ensembles d'états sont des \texttt{frozenset}.
\item \textbf{Nommage} : calculs (\texttt{accessible\_states}), prédicats
      (\texttt{is\_*}), conversions (\texttt{to\_*}).
\item \textbf{Transitions $\varepsilon$} : notées \texttt{''} comme dans automata-lib.
\item \textbf{DFA partiels} : si \texttt{allow\_partial} n'est pas précisé, il est
      déduit des transitions ; les états sans transition sortante peuvent être
      omis du dictionnaire \texttt{transitions}.
\item \textbf{Compatibilité} : les méthodes d'automata-lib qui portent le même
      nom (\texttt{union}, \texttt{complement}, \texttt{reverse}...) sont
      redéfinies avec la même signature et la même sémantique ; les opérateurs
      \texttt{|}, \texttt{\&}, \texttt{-}, \texttt{\textasciitilde} continuent de
      fonctionner.
\end{itemize}

\subsection{Comment lire ce document}

Chaque fonction est présentée avec sa description, ses paramètres, sa complexité
temporelle (tirés de sa docstring), puis un \textbf{exemple minimal autonome} et
sa \textbf{sortie réelle} (le document est généré en exécutant les exemples). Les
exemples sont aussi fournis séparément dans \texttt{docs/exemples/} (un fichier
\texttt{.py} par exemple) et le test \texttt{tests/test\_doc\_examples.py} les
exécute tous à chaque lancement de \texttt{pytest}. Remarque : l'ordre d'affichage
des \texttt{set} Python de chaînes peut varier d'une exécution à l'autre.
"""


def recap_table() -> str:
    rows = []
    for num, name, methods in ALGORITHMS:
        level = 1 if num <= 41 else (2 if num <= 54 else 3)
        rows.append(f"{num} & {level} & {tex_escape(name)} & "
                    r"\texttt{" + tex_escape(methods) + r"} \\")
    return r"""
\section{Récapitulatif des 62 algorithmes du cahier des charges}\label{sec:recap}
{\small
\begin{longtable}{@{}r c >{\raggedright\arraybackslash}p{6.3cm} >{\raggedright\arraybackslash}p{6.4cm}@{}}
\toprule
\textbf{N°} & \textbf{Niv.} & \textbf{Algorithme} & \textbf{Méthode(s)} \\
\midrule
\endhead
""" + "\n".join(rows) + r"""
\bottomrule
\end{longtable}}
En plus du cahier des charges : interface \texttt{Language} (union, intersection,
concaténation, étoile, miroir, \emph{shuffle}, quotients sur des langages),
contre-exemples (\texttt{distinguishing\_word}), automate de Glushkov,
\texttt{Regex.simplify}, mise en forme normale de Chomsky, grammaires de types 0
et 1, grammaire $\to$ automate à pile, traces d'automates à pile, animation
HTML, monoïde des transitions (apériodicité, théorème de Schützenberger),
générateur d'exercices corrigés.
"""


QUALITY = r"""
\section{Qualité, tests et limites}

\begin{itemize}[nosep]
\item \textbf{Tests} : plus de 800 tests \texttt{pytest} (\texttt{python -m pytest}),
      couverture de code 97\,\%. Chaque algorithme est testé sur des cas nominaux,
      limites, vides, avec états inaccessibles ou puits, et comparé à un oracle :
      énumération exhaustive des mots courts et/ou implémentation de référence
      d'automata-lib (tests aléatoires à graines fixées).
\item \textbf{Style} : PEP\,8 vérifié par \texttt{flake8} (lignes de 100 caractères),
      annotations de type, docstrings au format numpydoc avec complexité.
\item \textbf{Limites connues} : les grammaires utilisent des terminaux d'un caractère
      pour l'analyse syntaxique ; \texttt{Grammar.generate} est un semi-algorithme
      pour les grammaires de type 0 ; la simulation des automates à pile (héritée
      d'automata-lib) peut ne pas terminer sur un mot rejeté avec une grammaire
      récursive à gauche ; les algorithmes privilégient la lisibilité (version
      « livre ») à la performance.
\item \textbf{Anomalie relevée dans automata-lib 9.2.0} : \texttt{NFA.left\_quotient}
      et \texttt{NFA.right\_quotient} lèvent \texttt{MissingStateError} sur certains
      automates (l'état initial calculé n'a pas de transition) ; les quotients de
      l'extension n'ont pas ce problème (cf. \texttt{tests/test\_properties.py}).
\end{itemize}
"""


def build(out_pdf: Path) -> None:
    examples_dir = DOCS / "exemples"
    if examples_dir.exists():
        shutil.rmtree(examples_dir)
    examples_dir.mkdir(parents=True)
    work = Path(tempfile.mkdtemp())
    body = [PREAMBLE, r"\begin{document}", title_page(), r"\tableofcontents", r"\newpage",
            INTRODUCTION, recap_table()]
    number = 0
    for section in SECTIONS:
        body.append(r"\section{" + tex_escape(section["title"]) + "}")
        body.append(section.get("intro", ""))
        for key in ("figure", "figure2"):
            if key in section:
                var = "A" if key == "figure2" or "A = " in section[key] else None
                tikz = figure_tikz(section[key], work, var or "A")
                body.append(r"\begin{center}" + tikz + r"\\[2pt]{\small\emph{"
                            + section[key + "_caption"] + r"}}\end{center}")
        if section.get("tree_figure"):
            from automata_extensions.grammar import ContextFreeGrammar
            g = ContextFreeGrammar.from_string("E -> E+T | T\nT -> T*F | F\nF -> (E) | a")
            body.append(r"\begin{center}\begin{tikzpicture}[level distance=9mm, sibling distance=4mm]"
                        + g.parse("a+a*a").to_tikz().replace("$\\varepsilon$", "$\\varepsilon$")
                        + r"\end{tikzpicture}\\[2pt]{\small\emph{Arbre de dérivation de "
                          r"\texttt{a+a*a} (grammaire des expressions arithmétiques).}}\end{center}")
        for title, path, code in section["entries"]:
            number += 1
            output = run_example(code, work)
            slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")[:40]
            (examples_dir / f"{number:03d}_{slug}.py").write_text(
                f'r"""Exemple {number} : {title}\n\nSortie attendue :\n\n'
                + "\n".join("    " + line for line in output.splitlines())
                + '\n"""\n\n' + code + "\n", encoding="utf-8")
            body.append(r"\subsection{\texttt{" + tex_escape(title) + "}}")
            body.append(r"\label{ex:" + str(number) + "}")
            body.append(doc_block(path))
            body.append(code_block(code))
            body.append(output_block(output))
    body.append(QUALITY)
    body.append(r"\end{document}")
    tex = "\n".join(body)
    tex = tex.replace(r"\begin{Verbatim}[commandchars=\\\{\}", r"\begin{Verbatim}[commandchars=\\\{\}")
    styles = FORMATTER.get_style_defs()
    tex = tex.replace(r"\begin{document}", styles + "\n" + r"\begin{document}", 1)
    build_dir = DOCS / "build"
    build_dir.mkdir(exist_ok=True)
    (build_dir / "documentation.tex").write_text(tex, encoding="utf-8")
    for _ in range(3):  # 3 passes : table des matières, longtable, références
        result = subprocess.run(["xelatex", "-interaction=nonstopmode", "documentation.tex"],
                                cwd=build_dir, capture_output=True, text=True,
                                errors="replace")
    log = (build_dir / "documentation.log").read_text(errors="replace")
    missing = sorted(set(re.findall(r"Missing character: There is no (.) ", log)))
    if missing:
        print("caractères manquants :", missing)
    if result.returncode != 0 or not (build_dir / "documentation.pdf").exists():
        print(result.stdout[-4000:])
        raise SystemExit("échec de la compilation LaTeX")
    shutil.copy(build_dir / "documentation.pdf", out_pdf)
    print(f"{number} exemples ; PDF écrit : {out_pdf}")


if __name__ == "__main__":
    build(DOCS / "documentation.pdf")
