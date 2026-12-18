"""Génère (et exécute) les notebooks de démonstration du dossier notebooks/.

Usage : python tools/build_notebooks.py
"""

from pathlib import Path

import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks"

INTRO = """> Extension de **automata-lib 9.2.0** — notebook de démonstration.
> Exécuter les cellules dans l'ordre (*Kernel → Restart & Run All*).
> Graphviz doit être installé pour l'affichage des automates."""

NOTEBOOKS = {}

# ----------------------------------------------------------------------
NOTEBOOKS["01_analyse_et_parcours.ipynb"] = [
    ("md", "# 1. Analyser un automate : parcours, accessibilité, émondage\n\n" + INTRO),
    ("md", """## Exercice (type TD)

On considère l'automate déterministe suivant sur Σ = {a, b}.

1. Quels états sont accessibles ? co-accessibles ? utiles ?
2. Émonder l'automate.
3. Le langage reconnu est-il vide ? fini ?
4. Simuler l'automate sur `abab` et `abba`."""),
    ("code", """from automata_extensions.fa import ExtendedDFA, ExtendedNFA

A = ExtendedDFA(
    states={'q0', 'q1', 'q2', 'q3', 'q4'},
    input_symbols={'a', 'b'},
    transitions={
        'q0': {'a': 'q1', 'b': 'q3'},
        'q1': {'a': 'q1', 'b': 'q2'},
        'q2': {'a': 'q1'},
        'q3': {'a': 'q3', 'b': 'q3'},   # état puits
        'q4': {'a': 'q2', 'b': 'q0'},   # état inaccessible
    },
    initial_state='q0',
    final_states={'q2'},
)
A   # affichage graphique automatique (SVG)"""),
    ("md", "Le DFA est **partiel** (`q2` n'a pas de transition sur `b`) : l'extension le détecte toute seule (`allow_partial` déduit). La table de transitions :"),
    ("code", "print(A.transition_table())"),
    ("md", "## Parcours en profondeur et en largeur"),
    ("code", """print("DFS itératif :", A.dfs_iterative())
print("DFS récursif :", A.dfs_recursive())
print("BFS par niveaux :", A.bfs_levels())
print("Plus courts mots :", A.shortest_paths())"""),
    ("md", "## Accessibilité, co-accessibilité, états utiles"),
    ("code", """print("accessibles    :", sorted(A.accessible_states()))
print("co-accessibles :", sorted(A.coaccessible_states()))
print("utiles         :", sorted(A.useful_states()))
print("q4 accessible ?", A.is_accessible('q4'), "| q3 co-accessible ?", A.is_coaccessible('q3'))"""),
    ("md", "## Émondage (*trim*) — aucune méthode ne modifie `A`"),
    ("code", """T = A.trim()
print("A émondé ?", A.is_trim(), "| T émondé ?", T.is_trim())
T"""),
    ("md", "## Composantes fortement connexes, cycles, décisions"),
    ("code", """print("CFC (Tarjan) :", A.strongly_connected_components())
print("cycle ?", A.has_cycle(), "| cycle depuis q2 ?", A.has_cycle_from('q2'))
print("langage vide ?", A.is_empty(), "| fini ?", A.is_finite())
print("prédécesseurs de q2 :", sorted(A.predecessors_of('q2')))"""),
    ("md", "## Simulation détaillée"),
    ("code", """print(A.run("abab"))
print(A.run("abba"))"""),
    ("code", """from IPython.display import Markdown
Markdown(A.run("aab").table())"""),
    ("md", "Animation HTML autonome (à ouvrir dans un navigateur) :"),
    ("code", """A.animate("aabab", path="animation_A.html");
print("fichier animation_A.html écrit")"""),
    ("md", "## Un ε-NFA : ε-fermetures et simulation par ensembles d'états"),
    ("code", """N = ExtendedNFA(
    states={0, 1, 2, 3, 4},
    input_symbols={'a', 'b'},
    transitions={0: {'': {1}, 'a': {0}, 'b': {0}}, 1: {'a': {2}}, 2: {'b': {3}}, 3: {'b': {4}}},
    initial_state=0,
    final_states={4},
)
print("ε-fermeture(0) =", set(N.epsilon_closure(0)))
print("déterministe ?", N.is_deterministic(), "| complet ?", N.is_complete())
print(N.run("babb"))
N"""),
    ("md", "## Exports : DOT, TikZ (pour un rapport LaTeX)"),
    ("code", "print(T.to_dot())"),
    ("code", "print(T.to_tikz())"),
]

# ----------------------------------------------------------------------
NOTEBOOKS["02_determinisation_minimisation.ipynb"] = [
    ("md", "# 2. Déterminisation, minimisation, opérations\n\n" + INTRO),
    ("md", """## Exercice classique : (a|b)*abb

Construire un DFA minimal reconnaissant les mots qui se terminent par `abb`,
à partir d'un NFA, puis vérifier le résultat de trois façons différentes."""),
    ("code", """from automata_extensions.fa import ExtendedDFA, ExtendedNFA

N = ExtendedNFA(
    states={0, 1, 2, 3},
    input_symbols={'a', 'b'},
    transitions={0: {'a': {0, 1}, 'b': {0}}, 1: {'b': {2}}, 2: {'b': {3}}},
    initial_state=0,
    final_states={3},
)
N"""),
    ("md", "### Construction des sous-ensembles"),
    ("code", """D = N.determinize()
print(D.transition_table())
D"""),
    ("code", """D = D.relabel()   # renommage q0, q1, ... dans l'ordre du BFS
print(D.transition_table())"""),
    ("md", "### Minimisation de Moore, étape par étape"),
    ("code", """B = ExtendedDFA(
    states={'A', 'B', 'C', 'D', 'E'},
    input_symbols={'a', 'b'},
    transitions={'A': {'a': 'B', 'b': 'C'}, 'B': {'a': 'B', 'b': 'D'}, 'C': {'a': 'B', 'b': 'C'},
                 'D': {'a': 'B', 'b': 'E'}, 'E': {'a': 'B', 'b': 'C'}},
    initial_state='A', final_states={'E'},
)   # DFA « du dragon book » : A et C sont équivalents
for i, partition in enumerate(B.moore_steps()):
    print(f"étape {i} :", " | ".join("{" + ",".join(sorted(b)) + "}" for b in partition))"""),
    ("code", """print("Paires distinguables et mot témoin :")
for pair, w in sorted(B.distinguishing_suffixes().items(), key=lambda kv: sorted(kv[0])):
    print(" ", sorted(pair), "->", repr(w))"""),
    ("code", """M = B.minimize()
print("B minimal ?", B.is_minimal(), "| M minimal ?", M.is_minimal())
M"""),
    ("md", "### Trois vérifications indépendantes"),
    ("code", """print("Moore ≅ Brzozowski :", M.is_isomorphic(B.brzozowski().complete()))
print("même langage que le NFA :", M.language_equals(N))
print("égalité selon automata-lib (DFA.__eq__) :", M == D)"""),
    ("md", "## Complément : ne pas oublier de compléter !"),
    ("code", """P = ExtendedDFA(states={0, 1}, input_symbols={'a', 'b'},
                transitions={0: {'a': 1}, 1: {'b': 0}}, initial_state=0, final_states={0})
print("P = (ab)*, partiel. Complément :")
C = P.complement()
print(C.transition_table())
print("'b' dans le complément ?", C.accepts('b'))"""),
    ("md", "## Produit cartésien et opérations booléennes"),
    ("code", """pair_a = ExtendedDFA(states={0, 1}, input_symbols={'a', 'b'},
                     transitions={0: {'a': 1, 'b': 0}, 1: {'a': 0, 'b': 1}},
                     initial_state=0, final_states={0})       # nombre pair de a
fin_b = ExtendedDFA(states={0, 1}, input_symbols={'a', 'b'},
                    transitions={0: {'a': 0, 'b': 1}, 1: {'a': 0, 'b': 1}},
                    initial_state=0, final_states={1})        # finit par b
I = pair_a.intersection(fin_b)
print(I.transition_table())
I"""),
    ("code", """print("inclusion  :", I.language_subset(fin_b), I.language_subset(pair_a))
print("disjoints ?", pair_a.language_disjoint(fin_b))
print("contre-exemple pair_a vs fin_b :", repr(pair_a.distinguishing_word(fin_b)))"""),
    ("md", "## Explosion exponentielle de la déterminisation"),
    ("code", """for n in range(1, 9):
    states = set(range(n + 1))
    trans = {0: {'a': {0, 1}, 'b': {0}}}
    for i in range(1, n):
        trans[i] = {'a': {i + 1}, 'b': {i + 1}}
    Nn = ExtendedNFA(states=states, input_symbols={'a', 'b'}, transitions=trans,
                     initial_state=0, final_states={n})
    print(f"n = {n} : NFA {n + 1} états -> DFA {len(Nn.determinize().states)} états")"""),
    ("md", "## Opérations rationnelles et quotients"),
    ("code", """L = pair_a.concatenate(fin_b).kleene_star()
print(type(L).__name__, "| accepte 'abab' ?", L.accepts('abab'))
Q = fin_b.quotient_left('a')
print("a⁻¹L == L ?", Q.language_equals(fin_b))
R = pair_a.quotient_right('a')
print("L·a⁻¹ = nombre impair de a ?", R.language_equals(pair_a.complement()))"""),
]

# ----------------------------------------------------------------------
NOTEBOOKS["03_expressions_rationnelles.ipynb"] = [
    ("md", "# 3. Expressions rationnelles, conversions, lemme d'Arden\n\n" + INTRO),
    ("code", """from automata_extensions import Regex, Language, SystemOfEquations, arden
r = Regex("(a|b)*abb")
print(r, "| nullable ?", r.nullable(), "| alphabet :", sorted(r.alphabet()))
print(r.ast_tree())"""),
    ("md", "## Dérivées de Brzozowski"),
    ("code", """for w in ["a", "ab", "abb", "abba"]:
    d = r.derivative_word(w)
    print(f"{w:>4}⁻¹L = {d}    (ε ∈ ? {d.nullable()})")"""),
    ("md", "Automate des dérivées : chaque état **est** une expression rationnelle."),
    ("code", """Dr = r.to_dfa()
print(Dr.transition_table())
Dr"""),
    ("md", "## Positions : firstpos, lastpos, followpos (« dragon book »)"),
    ("code", """print("linéarisée :", r.linearized())
print("firstpos   :", set(r.firstpos()))
print("lastpos    :", set(r.lastpos()))
for p, f in r.followpos().items():
    print(f"followpos({p}) = {set(f)}")
r.to_dfa("positions").relabel()"""),
    ("md", "## Thompson et Glushkov"),
    ("code", """T = Regex("a(b|c)*").to_nfa()
print("Thompson :", len(T.states), "états,", sum(1 for e in T.edges() if e[1] == ''), "transitions ε")
T"""),
    ("code", "Regex('a(b|c)*').to_glushkov_nfa()"),
    ("md", "## Automate → expression : élimination des états (pas à pas)"),
    ("code", """from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1, 2}, input_symbols={'a', 'b'},
                transitions={0: {'a': 1, 'b': 0}, 1: {'a': 2, 'b': 1}, 2: {'a': 0, 'b': 2}},
                initial_state=0, final_states={0})   # nombre de a multiple de 3
expr, steps = A.state_elimination()
for s in steps:
    print("éliminé :", s["eliminated"], "->", s["edges"])
print("\\nRésultat :", expr)"""),
    ("md", "## Automate → expression : système d'équations et lemme d'Arden"),
    ("code", """S = A.to_equations()
print(S)
steps = []
sol = S.solve(steps=steps)
print()
print("\\n".join(steps))"""),
    ("code", """print("arden('a', 'b') =", arden('a', 'b'))
print("trois méthodes équivalentes ?",
      A.to_regex('elimination').equivalent(A.to_regex('arden')),
      A.to_regex('arden').equivalent(A.to_regex('library')))"""),
    ("md", "## Simplification"),
    ("code", """for e in ["(a|b)*(a|b|ε)", "ε|aa*", "(a*b*)*", "xa|xb", "(ε|a)*"]:
    print(f"{e:>14}  ->  {Regex(e).simplify()}")"""),
    ("md", "## L'interface `Language` : on manipule des langages, pas des automates"),
    ("code", """L1 = Language.from_regex("a*b")
L2 = Language.from_regex("ab*")
print("L1 ∩ L2 =", L1 & L2)
print("L1 ∪ L2 (mots ≤ 3) :", (L1 | L2).enumerate(3))
print("L1 · L2 == a*bab* ?", (L1 + L2) == Language.from_regex("a*bab*"))
print("mélange ab ⧢ c :", Language.from_regex("ab").shuffle(Language.from_regex("c")).enumerate(3))
print("quotient (ab)⁻¹(ab)* =", Language.from_regex("(ab)*").quotient_left("ab"))"""),
]

# ----------------------------------------------------------------------
NOTEBOOKS["04_grammaires_et_algebre.ipynb"] = [
    ("md", "# 4. Grammaires, arbres de dérivation, objets algébriques\n\n" + INTRO),
    ("md", "## Grammaire régulière ↔ automate"),
    ("code", """from automata_extensions import Regex, RegularGrammar, ContextFreeGrammar, Grammar
from automata_extensions.fa import ExtendedDFA
A = Regex("(a|b)*abb").to_dfa().minimize().relabel()
G = A.to_grammar()
print(G)
print("type de Chomsky :", G.chomsky_type())
print("retour à l'automate équivalent ?", G.to_nfa().language_equals(A))
print("version linéaire à gauche :\\n" + str(A.to_left_grammar()))"""),
    ("md", "## Grammaire algébrique : expressions arithmétiques"),
    ("code", """E = ContextFreeGrammar.from_string('''
E -> E+T | T
T -> T*F | F
F -> (E) | a
''')
t = E.parse("a+a*a")
print(t)
print(t.draw())"""),
    ("code", "t   # rendu graphique de l'arbre (SVG)"),
    ("code", """print("dérivation gauche :", " ⇒ ".join(E.leftmost_derivation("a+a")))
print("dérivation droite :", " ⇒ ".join(E.rightmost_derivation("a+a")))
print("mots de longueur ≤ 3 :", E.generate(3))"""),
    ("code", """print("Forme normale de Chomsky :")
print(E.to_cnf())"""),
    ("md", "## Grammaire → automate à pile (trace de la pile)"),
    ("code", """anbn = ContextFreeGrammar.from_string("S -> aSb | ε")
print(anbn.to_pda().trace_str("aabb"))"""),
    ("md", "## Hiérarchie de Chomsky : aⁿbⁿcⁿ (grammaire contextuelle)"),
    ("code", """G1 = Grammar.from_string('''
S -> aSBC | aBC
CB -> BC
aB -> ab
bB -> bb
bC -> bc
cC -> cc
''')
print("type :", G1.chomsky_type(), "| mots ≤ 9 :", G1.generate(9))"""),
    ("md", "## Myhill–Nerode, résiduels, morphismes"),
    ("code", """B = ExtendedDFA(
    states={'A', 'B', 'C', 'D', 'E'}, input_symbols={'a', 'b'},
    transitions={'A': {'a': 'B', 'b': 'C'}, 'B': {'a': 'B', 'b': 'D'}, 'C': {'a': 'B', 'b': 'C'},
                 'D': {'a': 'B', 'b': 'E'}, 'E': {'a': 'B', 'b': 'C'}},
    initial_state='A', final_states={'E'})
print("classes de Myhill–Nerode :", B.nerode_classes())
R = B.residual_automaton()
print(R.transition_table())
print("morphisme B -> minimal :", B.find_morphism(B.minimize()))"""),
    ("md", "## Monoïde syntaxique et langages sans étoile (Schützenberger)"),
    ("code", """from IPython.display import Markdown
M = Regex("(ab)*").to_dfa().syntactic_monoid()
print(M)
print("taille :", len(M), "| apériodique ?", M.is_aperiodic(), "| idempotents :", M.idempotents())
Markdown(M.to_markdown())"""),
    ("code", """for e in ["(ab)*", "(aa)*", "(a|b)*abb", "a*b*"]:
    m = Regex(e).to_dfa(alphabet="ab").syntactic_monoid()
    print(f"{e:>10} : |M| = {len(m):2}  sans étoile ? {m.is_aperiodic()}")"""),
    ("md", "## Bonus : générateur d'exercices corrigés"),
    ("code", """from automata_extensions import generate_exercise
ex = generate_exercise("minimisation", seed=1)
print(ex.statement)
print("\\n--- corrigé ---")
print(ex.solution_text)"""),
]


def build() -> None:
    OUT.mkdir(exist_ok=True)
    for name, cells in NOTEBOOKS.items():
        nb = new_notebook()
        nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3",
                                     "language": "python"}
        nb.cells = [new_markdown_cell(src) if kind == "md" else new_code_cell(src)
                    for kind, src in cells]
        ExecutePreprocessor(timeout=300, kernel_name="python3").preprocess(
            nb, {"metadata": {"path": str(OUT)}})
        nbformat.write(nb, OUT / name)
        print("écrit :", OUT / name)


if __name__ == "__main__":
    build()
