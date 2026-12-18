"""Catalogue de la documentation : une entrée par fonction / méthode / classe,
chacune avec un exemple minimal **autonome** (copier-coller-exécuter).

Ce fichier est la source unique du PDF (``tools/build_doc.py``), des scripts
``docs/exemples/*.py`` et du test ``tests/test_doc_examples.py`` qui exécute
chaque exemple : la documentation ne peut donc pas devenir fausse sans que
les tests échouent.
"""

# Automates réutilisés (copiés dans chaque exemple pour qu'il soit autonome)
DFA_ENONCE = """from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
                initial_state='q0', final_states={'q2'})"""

DFA_PUITS = """from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={'q0', 'q1', 'q2', 'q3'}, input_symbols={'a', 'b'},
                transitions={'q0': {'a': 'q1', 'b': 'q2'}, 'q1': {'a': 'q1', 'b': 'q1'},
                             'q2': {'a': 'q2', 'b': 'q2'}, 'q3': {'a': 'q0', 'b': 'q1'}},
                initial_state='q0', final_states={'q1'})   # q2 puits, q3 inaccessible"""

DFA_MOD3 = """from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1, 2}, input_symbols={'a', 'b'},
                transitions={0: {'a': 1, 'b': 0}, 1: {'a': 2, 'b': 1}, 2: {'a': 0, 'b': 2}},
                initial_state=0, final_states={0})   # nombre de a multiple de 3"""

DFA_DRAGON = """from automata_extensions.fa import ExtendedDFA
B = ExtendedDFA(states={'A', 'B', 'C', 'D', 'E'}, input_symbols={'a', 'b'},
                transitions={'A': {'a': 'B', 'b': 'C'}, 'B': {'a': 'B', 'b': 'D'},
                             'C': {'a': 'B', 'b': 'C'}, 'D': {'a': 'B', 'b': 'E'},
                             'E': {'a': 'B', 'b': 'C'}},
                initial_state='A', final_states={'E'})   # A et C sont équivalents"""

NFA_EPS = """from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3, 4}, input_symbols={'a', 'b'},
                transitions={0: {'': {1}, 'a': {0}, 'b': {0}}, 1: {'a': {2}},
                             2: {'b': {3}}, 3: {'b': {4}}},
                initial_state=0, final_states={4})   # (a|b)*abb, avec une ε-transition"""

NFA_ABB = """from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3}, input_symbols={'a', 'b'},
                transitions={0: {'a': {0, 1}, 'b': {0}}, 1: {'b': {2}}, 2: {'b': {3}}},
                initial_state=0, final_states={3})   # (a|b)*abb"""

ANBN = """from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> aSb | ε")"""

ARITH = """from automata_extensions.grammar import ContextFreeGrammar
E = ContextFreeGrammar.from_string('''
E -> E+T | T
T -> T*F | F
F -> (E) | a''')"""

M = "automata_extensions.fa.mixins."

SECTIONS = [
    # ==================================================================
    {
        "title": "Classes d'automates étendus",
        "intro": r"""Les trois classes \texttt{ExtendedDFA}, \texttt{ExtendedNFA} et
\texttt{ExtendedGNFA} héritent à la fois de \texttt{ExtendedFA} (qui réunit tous
les mixins) et de la classe correspondante d'automata-lib. Elles s'utilisent
exactement comme \texttt{DFA}, \texttt{NFA} et \texttt{GNFA} : toutes les
méthodes d'origine restent disponibles, et les constructeurs de la bibliothèque
(\texttt{from\_nfa}, \texttt{from\_regex}...) renvoient des objets étendus.""",
        "entries": [
            ("ExtendedDFA", "automata_extensions.fa.dfa.ExtendedDFA", DFA_ENONCE + """
print(A.allow_partial)            # déduit automatiquement : DFA partiel
print(A.accepts('aba'), A.accepts('ab'), A.accepts('b'))"""),
            ("ExtendedNFA", "automata_extensions.fa.nfa.ExtendedNFA", NFA_EPS + """
print(N.accepts('babb'), N.accepts('ab'))
print(type(ExtendedNFA.from_regex('ab*')).__name__)   # constructeur d'automata-lib"""),
            ("ExtendedGNFA", "automata_extensions.fa.gnfa.ExtendedGNFA", DFA_ENONCE + """
G = A.to_gnfa()                     # GNFA étendu
print(type(G).__name__, G.to_regex())
print(len(G.states), len(G.accessible_states()))   # algorithmes de graphe disponibles"""),
            ("ExtendedFA.input_parameters", "automata_extensions.fa.base.ExtendedFA.input_parameters",
             """from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1}, input_symbols={'a'}, transitions={0: {'a': 1}},
                initial_state=0, final_states={1})
print(A.input_parameters['states'])
print(A.copy().accepts('a'))   # copy() et repr() en dépendent"""),
        ],
    },
    # ==================================================================
    {
        "title": "Parcours de graphe",
        "module": M + "parcours",
        "figure": DFA_PUITS,
        "figure_caption": "Automate utilisé dans plusieurs exemples : q2 est un puits, q3 est inaccessible.",
        "intro": r"""Un automate est vu comme un graphe orienté étiqueté. Les
parcours visitent les successeurs dans un ordre déterministe (tri des noms), ce
qui rend les résultats reproductibles. Le parcours en profondeur existe en
version récursive et itérative (pile explicite) ; Tarjan et la détection de
cycles sont itératifs, pour ne jamais dépasser la limite de récursion de
Python.""",
        "entries": [
            ("edges()", M + "parcours.ParcoursMixin.edges", NFA_EPS + """
print(N.edges()[:4])"""),
            ("dfs_recursive(start=None)", M + "parcours.ParcoursMixin.dfs_recursive", DFA_PUITS + """
print(A.dfs_recursive())
print(A.dfs_recursive('q3'))"""),
            ("dfs_iterative(start=None)", M + "parcours.ParcoursMixin.dfs_iterative", DFA_PUITS + """
print(A.dfs_iterative())"""),
            ("dfs(start=None, recursive=False)", M + "parcours.ParcoursMixin.dfs", DFA_PUITS + """
print(A.dfs(), A.dfs(recursive=True))"""),
            ("bfs(start=None)", M + "parcours.ParcoursMixin.bfs", DFA_PUITS + """
print(A.bfs())"""),
            ("bfs_levels(start=None)", M + "parcours.ParcoursMixin.bfs_levels", DFA_PUITS + """
print(A.bfs_levels())"""),
            ("shortest_paths(start=None)", M + "parcours.ParcoursMixin.shortest_paths", NFA_EPS + """
print(N.shortest_paths())"""),
            ("reachable_from(state)", M + "parcours.ParcoursMixin.reachable_from", DFA_PUITS + """
print(sorted(A.reachable_from('q3')))"""),
            ("successors_of(state)", M + "parcours.ParcoursMixin.successors_of", DFA_PUITS + """
print(sorted(A.successors_of('q0')))"""),
            ("predecessors_of(state, transitive=False)", M + "parcours.ParcoursMixin.predecessors_of",
             DFA_PUITS + """
print(sorted(A.predecessors_of('q1')))
print(sorted(A.predecessors_of('q0', transitive=True)))"""),
            ("strongly_connected_components()", M + "parcours.ParcoursMixin.strongly_connected_components",
             """from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={'A', 'B', 'C', 'D'}, input_symbols={'a', 'b'},
                transitions={'A': {'a': {'B'}}, 'B': {'a': {'A'}, 'b': {'C'}},
                             'C': {'b': {'D'}}, 'D': {'a': {'C'}}},
                initial_state='A', final_states={'D'})
print([sorted(c) for c in N.strongly_connected_components()])"""),
            ("has_cycle()", M + "parcours.ParcoursMixin.has_cycle", DFA_MOD3 + """
print(A.has_cycle())"""),
            ("has_cycle_from(state)", M + "parcours.ParcoursMixin.has_cycle_from",
             """from automata_extensions.fa import ExtendedNFA
N = ExtendedNFA(states={0, 1, 2, 3}, input_symbols={'a'},
                transitions={0: {'a': {1}}, 2: {'a': {3}}, 3: {'a': {2}}},
                initial_state=0, final_states={1})
print(N.has_cycle(), N.has_cycle_from(0), N.has_cycle_from(2))"""),
        ],
    },
    # ==================================================================
    {
        "title": "Analyse des états et décisions",
        "module": M + "analyse",
        "intro": r"""Un état est \emph{accessible} s'il est atteignable depuis l'état
initial, \emph{co-accessible} si un état final est atteignable depuis lui,
\emph{utile} s'il est les deux. Les problèmes de décision (langage vide, fini,
universel) se ramènent à des parcours : le langage est vide si aucun état final
n'est accessible ; il est infini si un cycle d'états utiles lit au moins un
symbole (un cycle de transitions $\varepsilon$ ne suffit pas).""",
        "entries": [
            ("accessible_states()", M + "analyse.AnalyseMixin.accessible_states", DFA_PUITS + """
print(sorted(A.accessible_states()))"""),
            ("is_accessible(state)", M + "analyse.AnalyseMixin.is_accessible", DFA_PUITS + """
print(A.is_accessible('q2'), A.is_accessible('q3'))"""),
            ("coaccessible_states()", M + "analyse.AnalyseMixin.coaccessible_states", DFA_PUITS + """
print(sorted(A.coaccessible_states()))"""),
            ("is_coaccessible(state)", M + "analyse.AnalyseMixin.is_coaccessible", DFA_PUITS + """
print(A.is_coaccessible('q3'), A.is_coaccessible('q2'))"""),
            ("useful_states()", M + "analyse.AnalyseMixin.useful_states", DFA_PUITS + """
print(sorted(A.useful_states()))"""),
            ("induced_subautomaton(states)", M + "analyse.AnalyseMixin.induced_subautomaton", DFA_PUITS + """
S = A.induced_subautomaton({'q0', 'q2'})
print(sorted(S.states), S.is_empty())"""),
            ("trim()", M + "analyse.AnalyseMixin.trim", DFA_PUITS + """
T = A.trim()
print(sorted(T.states), T.is_trim())
print(sorted(A.states))          # A n'est pas modifié"""),
            ("is_trim()", M + "analyse.AnalyseMixin.is_trim", DFA_PUITS + """
print(A.is_trim(), A.trim().is_trim())"""),
            ("is_empty()", M + "analyse.AnalyseMixin.is_empty", DFA_PUITS + """
print(A.is_empty(), A.induced_subautomaton({'q0', 'q2'}).is_empty())"""),
            ("is_finite() / is_infinite()", M + "analyse.AnalyseMixin.is_finite",
             """from automata_extensions import Regex
print(Regex('ab|ba').to_dfa().is_finite(), Regex('ab*').to_dfa().is_infinite())"""),
            ("is_universal()", M + "analyse.AnalyseMixin.is_universal",
             """from automata_extensions import Regex
print(Regex('(a|b)*').to_dfa().is_universal(), Regex('a*').to_dfa(alphabet='ab').is_universal())"""),
            ("is_deterministic()", M + "analyse.AnalyseMixin.is_deterministic", NFA_EPS + """
print(N.is_deterministic(), N.determinize().is_deterministic())"""),
            ("epsilon_closure(states)", M + "analyse.AnalyseMixin.epsilon_closure", NFA_EPS + """
print(sorted(N.epsilon_closure(0)), sorted(N.epsilon_closure({0, 3})))"""),
            ("accepts(word)", M + "analyse.AnalyseMixin.accepts", NFA_EPS + """
print([w for w in ['abb', 'babb', 'ab', ''] if N.accepts(w)])"""),
            ("is_complete()", M + "analyse.AnalyseMixin.is_complete", DFA_ENONCE + """
print(A.is_complete(), A.complete().is_complete())"""),
            ("is_prefix_closed()", M + "analyse.AnalyseMixin.is_prefix_closed",
             """from automata_extensions import Regex
print(Regex('a*').to_dfa(alphabet='ab').is_prefix_closed(), Regex('a*b').to_dfa().is_prefix_closed())"""),
            ("largest_prefix_closed_sublanguage()", M + "analyse.AnalyseMixin.largest_prefix_closed_sublanguage",
             """from automata_extensions import Regex, Language
A = Regex('a*|a*ba*').to_dfa()          # mots ayant au plus un b
P = A.largest_prefix_closed_sublanguage()
print(Language.from_automaton(P) == Language.from_automaton(A))
B = Regex('(ab)*').to_dfa()
print(B.largest_prefix_closed_sublanguage().to_regex())   # seul ε a tous ses préfixes dans L"""),
        ],
    },
    # ==================================================================
    {
        "title": "Transformations et opérations rationnelles",
        "module": M + "transformations",
        "figure": NFA_ABB,
        "figure_caption": "NFA de $(a|b)^*abb$ : point de départ de la déterminisation.",
        "figure2": NFA_ABB + "\nA = N.determinize().relabel()",
        "figure2_caption": "Son déterminisé par la construction des sous-ensembles (états renommés).",
        "intro": r"""Aucune transformation ne modifie l'automate : chacune renvoie un
nouvel objet, ce qui permet d'enchaîner les appels
(\texttt{A.trim().complete().complement().minimize()}). Les opérations qui
combinent deux automates les ramènent d'abord au même alphabet (piège classique
n°4 de l'énoncé).""",
        "entries": [
            ("relabel(prefix='q', start=0)", M + "transformations.TransformationsMixin.relabel", NFA_ABB + """
print(sorted(N.determinize().states, key=len)[:2])
print(sorted(N.determinize().relabel().states))"""),
            ("with_alphabet(symbols)", M + "transformations.TransformationsMixin.with_alphabet", DFA_ENONCE + """
B = A.with_alphabet({'c'})
print(sorted(B.input_symbols), B.accepts('abc'))"""),
            ("complete(sink=None)", M + "transformations.TransformationsMixin.complete", DFA_ENONCE + """
print(A.complete().transition_table())"""),
            ("determinize(include_empty=False)", M + "transformations.TransformationsMixin.determinize", NFA_ABB + """
print(N.determinize().transition_table())"""),
            ("complement(*, retain_names=False, minify=False)", M + "transformations.TransformationsMixin.complement",
             DFA_ENONCE + """
C = A.complement()          # aussi accessible par ~A
print(C.accepts(''), C.accepts('ab'), C.accepts('abb'), (~A).accepts('abb'))"""),
            ("remove_epsilon()", M + "transformations.TransformationsMixin.remove_epsilon", NFA_EPS + """
R = N.remove_epsilon()
print(any(a == '' for _, a, _ in R.edges()), R.language_equals(N))"""),
            ("reverse()", M + "transformations.TransformationsMixin.reverse", DFA_ENONCE + """
R = A.reverse()
print(R.accepts('aba'), R.accepts('ba'), R.accepts('ab'))"""),
            ("reverse_determinize()", M + "transformations.TransformationsMixin.reverse_determinize", NFA_ABB + """
print(N.reverse_determinize().relabel().transition_table())"""),
            ("product(other, mode='intersection')", M + "transformations.TransformationsMixin.product", DFA_MOD3 + """
from automata_extensions import Regex
P = A.product(Regex('(a|b)*b').to_dfa(), 'intersection')
print(len(P.states), P.accepts('aaab'), P.accepts('aab'))"""),
            ("union(other, method=None)", M + "transformations.TransformationsMixin.union",
             """from automata_extensions import Regex
A, B = Regex('a*').to_dfa(alphabet='ab'), Regex('b*').to_dfa(alphabet='ab')
U = A.union(B)                       # produit (deux DFA) ; aussi A | B
V = A.union(B, method='epsilon')     # nouvel état initial + ε
print(type(U).__name__, type(V).__name__, U.accepts('bbb'), V.accepts('ab'))"""),
            ("intersection(other)", M + "transformations.TransformationsMixin.intersection",
             """from automata_extensions import Regex
I = Regex('a*b').to_dfa().intersection(Regex('ab*').to_dfa())
print(I.to_regex())"""),
            ("difference(other)", M + "transformations.TransformationsMixin.difference",
             """from automata_extensions import Regex
D = Regex('a*').to_dfa().difference(Regex('aa').to_dfa())
print(D.accepts('aa'), D.accepts('aaa'))"""),
            ("symmetric_difference(other)", M + "transformations.TransformationsMixin.symmetric_difference",
             """from automata_extensions import Regex
X = Regex('a|b').to_dfa().symmetric_difference(Regex('b|c').to_dfa())
print([w for w in 'abc' if X.accepts(w)])"""),
            ("concatenate(other)", M + "transformations.TransformationsMixin.concatenate",
             """from automata_extensions import Regex
C = Regex('a*').to_dfa().concatenate(Regex('b').to_dfa())
print(C.accepts('aab'), C.accepts('ba'))"""),
            ("kleene_star() / star()", M + "transformations.TransformationsMixin.kleene_star",
             """from automata_extensions.fa import ExtendedDFA
A = ExtendedDFA(states={0, 1}, input_symbols={'a', 'b'}, transitions={0: {'a': 0, 'b': 1}},
                initial_state=0, final_states={1})       # a*b
S = A.kleene_star()
print(S.accepts(''), S.accepts('abab'), S.accepts('a'))   # 'a' ne doit pas être accepté"""),
            ("plus()", M + "transformations.TransformationsMixin.plus",
             """from automata_extensions import Regex
P = Regex('ab').to_dfa().plus()
print(P.accepts(''), P.accepts('abab'))"""),
            ("quotient_left(prefix)", M + "transformations.TransformationsMixin.quotient_left", DFA_ENONCE + """
Q = A.quotient_left('a')                  # a⁻¹L = b a*
print(Q.to_regex(), A.quotient_left('b').is_empty())"""),
            ("quotient_right(suffix, method='direct')", M + "transformations.TransformationsMixin.quotient_right",
             NFA_ABB + """
Q = N.quotient_right('bb')                # L (bb)⁻¹ = (a|b)*a
print(Q.to_regex(), N.quotient_right('bb', method='reverse').to_regex())"""),
            ("normalized()", M + "transformations.TransformationsMixin.normalized", DFA_ENONCE + """
Nz = A.normalized()
print(Nz.initial_state, sorted(Nz.final_states), Nz.edges()[:2])"""),
            ("brzozowski()", M + "transformations.TransformationsMixin.brzozowski", NFA_ABB + """
print(N.brzozowski().transition_table())"""),
        ],
    },
    # ==================================================================
    {
        "title": "Équivalence d'états et minimisation",
        "module": M + "minimisation",
        "figure": DFA_DRAGON,
        "figure_caption": "DFA non minimal : les états A et C sont équivalents.",
        "figure2": DFA_DRAGON + "\nA = B.minimize()",
        "figure2_caption": "Son automate minimal (classe {A, C} fusionnée).",
        "intro": r"""Deux états sont équivalents s'ils acceptent les mêmes suffixes.
L'algorithme de Moore part de la partition $\{F, Q\setminus F\}$ et la raffine
jusqu'à stabilité ; l'algorithme des paires calcule en plus, pour chaque couple
distinguable, un mot témoin de longueur minimale. Les calculs se font sur le DFA
accessible et complété associé à l'automate.""",
        "entries": [
            ("distinguishing_suffixes(accessible_only=True)", M + "minimisation.MinimisationMixin.distinguishing_suffixes",
             DFA_DRAGON + """
for pair, w in sorted(B.distinguishing_suffixes().items(), key=lambda kv: sorted(kv[0]))[:4]:
    print(sorted(pair), repr(w))"""),
            ("distinguishable_pairs(accessible_only=True)", M + "minimisation.MinimisationMixin.distinguishable_pairs",
             DFA_DRAGON + """
pairs = B.distinguishable_pairs()
print(len(pairs), frozenset({'A', 'C'}) in pairs)"""),
            ("moore_steps(accessible_only=True)", M + "minimisation.MinimisationMixin.moore_steps", DFA_DRAGON + """
for i, p in enumerate(B.moore_steps()):
    print(i, [sorted(b) for b in p])"""),
            ("equivalence_classes() / myhill_nerode_partition()",
             M + "minimisation.MinimisationMixin.equivalence_classes", DFA_DRAGON + """
print([sorted(b) for b in B.equivalence_classes()])"""),
            ("is_minimal()", M + "minimisation.MinimisationMixin.is_minimal", DFA_DRAGON + """
print(B.is_minimal(), B.minimize().is_minimal())"""),
            ("minimize(keep_sink=True)", M + "minimisation.MinimisationMixin.minimize", DFA_DRAGON + """
print(B.minimize().transition_table())"""),
        ],
    },
    # ==================================================================
    {
        "title": "Relations entre automates",
        "module": M + "relations",
        "intro": r"""Inclusion, égalité et disjonction se ramènent au test du vide d'un
produit cartésien : $L_1\subseteq L_2 \iff L_1\cap\overline{L_2}=\emptyset$. Un
parcours en largeur du produit « différence symétrique » fournit en prime un
plus court \emph{contre-exemple} quand deux automates ne sont pas équivalents.""",
        "entries": [
            ("language_subset(other)", M + "relations.RelationsMixin.language_subset",
             """from automata_extensions import Regex
A, B = Regex('ab*').to_dfa(), Regex('a(a|b)*').to_dfa()
print(A.language_subset(B), B.language_subset(A))"""),
            ("language_equals(other) / is_equivalent(other)", M + "relations.RelationsMixin.language_equals",
             NFA_ABB + """
D = N.determinize()
print(N.language_equals(D), D.is_equivalent(D.minimize()))"""),
            ("language_disjoint(other)", M + "relations.RelationsMixin.language_disjoint",
             """from automata_extensions import Regex
print(Regex('a+').to_dfa().language_disjoint(Regex('b+').to_dfa()))"""),
            ("distinguishing_word(other)", M + "relations.RelationsMixin.distinguishing_word",
             """from automata_extensions import Regex
A, B = Regex('(ab)*').to_dfa(), Regex('(a|b)*').to_dfa()
print(repr(A.distinguishing_word(B)), A.distinguishing_word(A.minimize()))"""),
            ("isomorphism(other)", M + "relations.RelationsMixin.isomorphism", DFA_MOD3 + """
print(A.isomorphism(A.relabel('p')))"""),
            ("is_isomorphic(other)", M + "relations.RelationsMixin.is_isomorphic", DFA_DRAGON + """
M = B.minimize()
print(B.is_isomorphic(M), M.is_isomorphic(B.brzozowski().complete()))"""),
        ],
    },
    # ==================================================================
    {
        "title": "Conversions",
        "module": M + "conversions",
        "intro": r"""Trois méthodes calculent une expression rationnelle à partir d'un
automate : l'élimination des états sur l'$\varepsilon$-AFN normalisé, la
résolution du système d'équations par le lemme d'Arden, et l'algorithme de
Kleene d'automata-lib (wrapper). Les résultats sont des objets \texttt{Regex}
simplifiés.""",
        "entries": [
            ("to_dfa()", M + "conversions.ConversionsMixin.to_dfa", NFA_EPS + """
D = N.to_dfa()
print(type(D).__name__, len(D.states))"""),
            ("to_nfa()", M + "conversions.ConversionsMixin.to_nfa", DFA_ENONCE + """
print(type(A.to_nfa()).__name__, A.to_nfa().accepts('ab'))"""),
            ("to_gnfa()", M + "conversions.ConversionsMixin.to_gnfa", DFA_ENONCE + """
print(type(A.to_gnfa()).__name__)"""),
            ("state_elimination(order=None)", M + "conversions.ConversionsMixin.state_elimination", DFA_MOD3 + """
regex, steps = A.state_elimination()
for s in steps:
    print(s['eliminated'], s['edges'])
print(regex)"""),
            ("to_equations()", M + "conversions.ConversionsMixin.to_equations", DFA_MOD3 + """
print(A.to_equations())"""),
            ("to_regex(method='elimination')", M + "conversions.ConversionsMixin.to_regex", NFA_EPS + """
for m in ['elimination', 'arden', 'library']:
    print(m, N.to_regex(m))"""),
            ("ExtendedGNFA.to_regex(method='library')", "automata_extensions.fa.gnfa.ExtendedGNFA.to_regex",
             DFA_ENONCE + """
print(A.to_gnfa().to_regex())"""),
        ],
    },
    # ==================================================================
    {
        "title": "Automates et grammaires régulières",
        "module": M + "grammaire",
        "intro": r"""Un automate se traduit en grammaire linéaire à droite (un
non-terminal par état, \texttt{S} pour l'état initial) ou à gauche ; la
conversion inverse est \texttt{RegularGrammar.to\_nfa()}.""",
        "entries": [
            ("to_grammar()", M + "grammaire.GrammaireMixin.to_grammar", DFA_ENONCE + """
print(A.to_grammar())"""),
            ("to_left_grammar()", M + "grammaire.GrammaireMixin.to_left_grammar", DFA_ENONCE + """
G = A.to_left_grammar()
print(G)
print(G.is_left_linear(), G.to_nfa().language_equals(A))"""),
            ("from_grammar(grammar)", M + "grammaire.GrammaireMixin.from_grammar",
             """from automata_extensions.fa import ExtendedNFA
from automata_extensions.grammar import RegularGrammar
G = RegularGrammar.from_string("S -> aS | b")
print(ExtendedNFA.from_grammar(G).accepts('aab'))"""),
        ],
    },
    # ==================================================================
    {
        "title": "Objets algébriques",
        "module": M + "algebre",
        "intro": r"""Le théorème de Myhill–Nerode identifie les états du DFA minimal
aux quotients à gauche (résiduels) $u^{-1}L$ du langage. Le monoïde syntaxique
(monoïde des transitions du DFA minimal) ne dépend que du langage ; d'après le
théorème de Schützenberger, il est apériodique si et seulement si le langage est
sans étoile.""",
        "entries": [
            ("nerode_classes()", M + "algebre.AlgebreMixin.nerode_classes", DFA_DRAGON + """
for word, block in B.nerode_classes().items():
    print(repr(word), sorted(block))"""),
            ("residual(word)", M + "algebre.AlgebreMixin.residual",
             """from automata_extensions import Regex
A = Regex('(a|b)*abb').to_dfa()
print(A.residual('ab').accepts('b'), A.residual('ab').accepts(''))"""),
            ("residuals()", M + "algebre.AlgebreMixin.residuals",
             """from automata_extensions import Regex
print(list(Regex('(a|b)*abb').to_dfa().residuals()))"""),
            ("residual_automaton()", M + "algebre.AlgebreMixin.residual_automaton", DFA_MOD3 + """
print(A.residual_automaton().transition_table())"""),
            ("is_morphism(other, mapping)", M + "algebre.AlgebreMixin.is_morphism", DFA_DRAGON + """
M = B.minimize()
phi = {'A': frozenset({'A', 'C'}), 'B': 'B', 'C': frozenset({'A', 'C'}), 'D': 'D', 'E': 'E'}
print(B.is_morphism(M, phi))"""),
            ("find_morphism(other)", M + "algebre.AlgebreMixin.find_morphism", DFA_DRAGON + """
from automata_extensions._utils import format_state
phi = B.find_morphism(B.minimize())
print({q: format_state(image) for q, image in sorted(phi.items())})"""),
            ("quotient_by(partition)", M + "algebre.AlgebreMixin.quotient_by", DFA_DRAGON + """
Q = B.quotient_by([{'A', 'C'}, {'B'}, {'D'}, {'E'}])
print(len(Q.states), Q.language_equals(B))"""),
            ("canonical_morphism()", M + "algebre.AlgebreMixin.canonical_morphism", DFA_DRAGON + """
print(sorted(B.canonical_morphism()['C']))"""),
            ("transition_monoid()", M + "algebre.AlgebreMixin.transition_monoid", DFA_MOD3 + """
m = A.transition_monoid()
print(len(m), list(m.elements))"""),
            ("syntactic_monoid()", M + "algebre.AlgebreMixin.syntactic_monoid",
             """from automata_extensions import Regex
m = Regex('(ab)*').to_dfa().syntactic_monoid()
print(m)"""),
        ],
    },
    # ==================================================================
    {
        "title": "La classe TransitionMonoid",
        "module": M + "algebre",
        "intro": r"""Chaque mot $w$ induit une transformation $f_w : q\mapsto
\delta(q,w)$ des états d'un DFA complet. \texttt{TransitionMonoid} énumère ces
transformations par un parcours en largeur des mots ; chaque élément est
représenté par le plus petit mot qui l'induit.""",
        "entries": [
            ("TransitionMonoid(dfa)", M + "algebre.TransitionMonoid",
             """from automata_extensions import Regex, TransitionMonoid
m = TransitionMonoid(Regex('(aa)*').to_dfa().minimize())
print(len(m), list(m))"""),
            ("transformation(word)", M + "algebre.TransitionMonoid.transformation", DFA_MOD3 + """
m = A.syntactic_monoid()
print(m.states, m.transformation('a'), m.transformation('aab'))"""),
            ("representative(word)", M + "algebre.TransitionMonoid.representative", DFA_MOD3 + """
m = A.syntactic_monoid()
print(repr(m.representative('abaab')), repr(m.representative('ba')))"""),
            ("multiply(u, v)", M + "algebre.TransitionMonoid.multiply", DFA_MOD3 + """
print(A.syntactic_monoid().multiply('aa', 'aa'))"""),
            ("table() / to_markdown()", M + "algebre.TransitionMonoid.table", DFA_MOD3 + """
m = A.syntactic_monoid()
print(m.table())
print(m.to_markdown())"""),
            ("idempotents()", M + "algebre.TransitionMonoid.idempotents",
             """from automata_extensions import Regex
print(Regex('(ab)*').to_dfa().syntactic_monoid().idempotents())"""),
            ("is_commutative()", M + "algebre.TransitionMonoid.is_commutative",
             """from automata_extensions import Regex
print(Regex('(aa)*').to_dfa().syntactic_monoid().is_commutative(),
      Regex('ab').to_dfa().syntactic_monoid().is_commutative())"""),
            ("is_aperiodic()", M + "algebre.TransitionMonoid.is_aperiodic",
             """from automata_extensions import Regex
for e in ['(ab)*', '(aa)*']:
    print(e, Regex(e).to_dfa().syntactic_monoid().is_aperiodic())"""),
            ("accepting_elements()", M + "algebre.TransitionMonoid.accepting_elements",
             """from automata_extensions import Regex
print(Regex('(aa)*').to_dfa().syntactic_monoid().accepting_elements())"""),
        ],
    },
    # ==================================================================
    {
        "title": "Simulation et animation",
        "module": M + "simulation",
        "intro": r"""\texttt{run(word)} renvoie une trace détaillée : la succession des
états (DFA) ou des ensembles d'états actifs, clos par $\varepsilon$-transitions
(NFA). \texttt{animate(word)} produit une page HTML autonome qui rejoue
l'exécution pas à pas (états actifs en jaune, dernière transition en
orange).""",
        "entries": [
            ("run(word)", M + "simulation.SimulationMixin.run", DFA_ENONCE + """
print(A.run('aba'))
print(A.run('abb'))"""),
            ("trace(word)", M + "simulation.SimulationMixin.trace", NFA_EPS + """
print([sorted(s) for s in N.trace('abb')])"""),
            ("ExecutionTrace (str, table, blocked, accepted)", M + "simulation.ExecutionTrace",
             DFA_ENONCE + """
t = A.run('ab')
print(t.accepted, t.blocked, t.states())
print(t.table())"""),
            ("animate(word, path=None, delay_ms=900)", M + "simulation.SimulationMixin.animate", DFA_ENONCE + """
html = A.animate('aba', path='animation.html')
print(html.count('<svg'), 'images ; fichier animation.html écrit')"""),
        ],
    },
    # ==================================================================
    {
        "title": "Visualisation et exports",
        "module": M + "visualisation",
        "intro": r"""Toutes les sorties dérivent de \texttt{to\_dot()}. Le rendu SVG, PDF et
PNG appelle le programme \texttt{dot} de Graphviz ; \texttt{to\_tikz()} demande à
Graphviz uniquement la position des états puis écrit lui-même le code TikZ (les
figures de ce document sont produites ainsi). Dans Jupyter, un automate
s'affiche directement, sans pygraphviz.""",
        "entries": [
            ("to_dot(highlight=(), highlight_edges=(), ...)",
             M + "visualisation.VisualisationMixin.to_dot", DFA_ENONCE + """
print(A.to_dot())"""),
            ("graph()", M + "visualisation.VisualisationMixin.graph", DFA_ENONCE + """
g = A.graph()                 # graphviz.Source, affichable dans Jupyter
print(type(g).__name__)"""),
            ("svg(path=None)", M + "visualisation.VisualisationMixin.svg", DFA_ENONCE + """
print(A.svg('automate.svg')[:38])"""),
            ("pdf(path=None) / png(path=None)", M + "visualisation.VisualisationMixin.pdf", DFA_ENONCE + """
print(A.pdf('automate.pdf')[:5], A.png('automate.png')[:4])"""),
            ("display()", M + "visualisation.VisualisationMixin.display", DFA_ENONCE + """
# Dans un notebook : A.display()  (ou simplement « A » en fin de cellule)
print(callable(A.display))"""),
            ("to_tikz(scale=1.6)", M + "visualisation.VisualisationMixin.to_tikz", DFA_ENONCE + """
print(A.to_tikz())"""),
            ("latex(path=None)", M + "visualisation.VisualisationMixin.latex", DFA_ENONCE + """
doc = A.latex('automate.tex')      # puis : pdflatex automate.tex
print(doc.splitlines()[0])"""),
            ("transition_table()", M + "visualisation.VisualisationMixin.transition_table", NFA_EPS + """
print(N.transition_table())"""),
            ("render_dot(dot, fmt='svg', path=None)", M + "visualisation.render_dot",
             """from automata_extensions.fa.mixins.visualisation import render_dot
print(render_dot('digraph { a -> b }', 'svg')[:38])"""),
        ],
    },
    # ==================================================================
    {
        "title": "Expressions rationnelles : la classe Regex",
        "module": "automata_extensions.regex.regex",
        "intro": r"""automata-lib représente une expression rationnelle par une simple
chaîne. La classe \texttt{Regex} lui donne une structure d'arbre (AST) immuable,
normalisée modulo associativité, commutativité et idempotence de l'union (ACI),
ce qui garantit la terminaison du calcul de l'automate des dérivées. Syntaxe :
\texttt{|} union, juxtaposition, \texttt{*}, \texttt{+}, \texttt{?},
parenthèses, \texttt{ε} (ou \texttt{()}) et \texttt{∅}.""",
        "entries": [
            ("Regex(expression)", "automata_extensions.regex.regex.Regex",
             """from automata_extensions import Regex
r = Regex("a(b|c)*")
print(r, repr(r), Regex("b|a") == Regex("a|b"))"""),
            ("to_library_string()", "automata_extensions.regex.regex.Regex.to_library_string",
             """from automata_extensions import Regex
from automata.fa.nfa import NFA
s = Regex("(a|ε)b").to_library_string()
print(s, NFA.from_regex(s).accepts_input('b'))"""),
            ("alphabet() / size()", "automata_extensions.regex.regex.Regex.alphabet",
             """from automata_extensions import Regex
r = Regex("a(b|c)*")
print(sorted(r.alphabet()), r.size())"""),
            ("ast_tree()", "automata_extensions.regex.regex.Regex.ast_tree",
             """from automata_extensions import Regex
print(Regex("a(b|c)*").ast_tree())"""),
            ("ast_dot()", "automata_extensions.regex.regex.Regex.ast_dot",
             """from automata_extensions import Regex
print(Regex("ab").ast_dot())"""),
            ("union / concat / star (opérateurs | et +)", "automata_extensions.regex.regex.Regex.union",
             """from automata_extensions import Regex
r = (Regex("a") | "b") + Regex("c").star()
print(r, Regex("a").concat("b").star())"""),
            ("simplify()", "automata_extensions.regex.regex.Regex.simplify",
             """from automata_extensions import Regex
for e in ["(a|b)*(a|b|ε)", "ε|aa*", "(a*b*)*", "xa|xb"]:
    print(e, '->', Regex(e).simplify())"""),
            ("nullable()", "automata_extensions.regex.regex.Regex.nullable",
             """from automata_extensions import Regex
print(Regex("a*b?").nullable(), Regex("a+").nullable())"""),
            ("is_empty()", "automata_extensions.regex.regex.Regex.is_empty",
             """from automata_extensions import Regex
print(Regex("a∅").is_empty(), Regex("∅*").is_empty())"""),
            ("derivative(symbol)", "automata_extensions.regex.regex.Regex.derivative",
             """from automata_extensions import Regex
r = Regex("(a|b)*abb")
print(r.derivative('a'), '|', r.derivative('b'))"""),
            ("derivative_word(word)", "automata_extensions.regex.regex.Regex.derivative_word",
             """from automata_extensions import Regex
print(Regex("(a|b)*abb").derivative_word("abb"))"""),
            ("accepts(word)", "automata_extensions.regex.regex.Regex.accepts",
             """from automata_extensions import Regex
r = Regex("(a|b)*abb")
print(r.accepts("babb"), r.accepts("abba"))"""),
            ("linearized() / positions()", "automata_extensions.regex.regex.Regex.linearized",
             """from automata_extensions import Regex
r = Regex("(a|b)*abb")
print(r.linearized(), r.positions())"""),
            ("firstpos() / lastpos() / followpos()", "automata_extensions.regex.regex.Regex.followpos",
             """from automata_extensions import Regex
r = Regex("(a|b)*abb")
print(set(r.firstpos()), set(r.lastpos()))
print({p: set(f) for p, f in r.followpos().items()})"""),
            ("to_nfa()", "automata_extensions.regex.regex.Regex.to_nfa",
             """from automata_extensions import Regex
T = Regex("a(b|c)*").to_nfa()
print(len(T.states), T.accepts("abcb"), T.accepts("b"))"""),
            ("to_glushkov_nfa()", "automata_extensions.regex.regex.Regex.to_glushkov_nfa",
             """from automata_extensions import Regex
print(Regex("a(b|c)*").to_glushkov_nfa().transition_table())"""),
            ("to_dfa(method='derivatives', alphabet=None)", "automata_extensions.regex.regex.Regex.to_dfa",
             """from automata_extensions import Regex
print(Regex("(a|b)*abb").to_dfa().transition_table())
print(len(Regex("(a|b)*abb").to_dfa("positions").states))"""),
            ("equivalent(other)", "automata_extensions.regex.regex.Regex.equivalent",
             """from automata_extensions import Regex
print(Regex("a(ba)*").equivalent("(ab)*a"), Regex("a*").equivalent("a+"))"""),
            ("from_library(text)", "automata_extensions.regex.regex.Regex.from_library",
             """from automata_extensions import Regex
print(Regex.from_library("a()b+"))"""),
        ],
    },
    # ==================================================================
    {
        "title": "Expressions rationnelles : AST et analyseur",
        "module": "automata_extensions.regex.ast",
        "intro": r"""Couche basse utilisée par \texttt{Regex} : nœuds immuables
(\texttt{Empty}, \texttt{Epsilon}, \texttt{Symbol}, \texttt{Union},
\texttt{Concat}, \texttt{Star}) et constructeurs intelligents qui appliquent les
identités élémentaires.""",
        "entries": [
            ("parse(text) / RegexSyntaxError", "automata_extensions.regex.parser.parse",
             """from automata_extensions.regex import parse, RegexSyntaxError
print(parse("a|b"))
try:
    parse("(a")
except RegexSyntaxError as e:
    print("erreur :", e)"""),
            ("union / concat / star / plus / optional", "automata_extensions.regex.ast.union",
             """from automata_extensions.regex import ast
a, b = ast.Symbol('a'), ast.Symbol('b')
print(ast.union(a, b, a), ast.concat(a, ast.EPSILON, b), ast.star(ast.star(a)),
      ast.plus(a), ast.optional(b), ast.concat(a, ast.EMPTY))"""),
            ("nullable / derivative / alphabet / size", "automata_extensions.regex.ast.derivative",
             """from automata_extensions.regex import ast, parse
n = parse("a*b")
print(ast.nullable(n), ast.derivative(n, 'a'), sorted(ast.alphabet(n)), ast.size(n))"""),
            ("simplify(node, factor=True)", "automata_extensions.regex.ast.simplify",
             """from automata_extensions.regex import ast, parse
print(ast.simplify(parse("ab|ac")), ast.simplify(parse("ab|ac"), factor=False))"""),
            ("positions(node, augmented=False)", "automata_extensions.regex.ast.positions",
             """from automata_extensions.regex import ast, parse
symbols, nul, first, last, follow = ast.positions(parse("ab*"))
print(symbols, nul, set(first), set(last), {p: set(f) for p, f in follow.items()})"""),
            ("to_string(node, library=False) / children / label / iter_nodes",
             "automata_extensions.regex.ast.to_string",
             """from automata_extensions.regex import ast, parse
n = parse("(a|ε)b")
print(ast.to_string(n), ast.to_string(n, library=True), [ast.label(x) for x in ast.iter_nodes(n)])"""),
        ],
    },
    # ==================================================================
    {
        "title": "Équations rationnelles et lemme d'Arden",
        "module": "automata_extensions.regex.arden",
        "intro": r"""\textbf{Lemme d'Arden.} Si $\varepsilon\notin A$, l'équation
$X = AX + B$ a pour unique solution $X = A^*B$. Le système associé à un
automate, $X_q = \sum_{q\xrightarrow{a}p} a X_p\ (+\varepsilon$ si $q$ est
final$)$, se résout par élimination des variables, comme un pivot de Gauss.""",
        "entries": [
            ("arden(a, b)", "automata_extensions.regex.arden.arden",
             """from automata_extensions import arden
print(arden("a", "b"), arden("a|b", "ε"))"""),
            ("SystemOfEquations(equations, order=None)", "automata_extensions.regex.arden.SystemOfEquations",
             """from automata_extensions import SystemOfEquations
S = SystemOfEquations({'X': ({'X': 'a', 'Y': 'b'}, '∅'), 'Y': ({'Y': 'b'}, 'ε')})
print(S)"""),
            ("SystemOfEquations.from_automaton(automaton)",
             "automata_extensions.regex.arden.SystemOfEquations.from_automaton", DFA_MOD3 + """
from automata_extensions import SystemOfEquations
print(SystemOfEquations.from_automaton(A))"""),
            ("solve(order=None, steps=None)", "automata_extensions.regex.arden.SystemOfEquations.solve",
             """from automata_extensions import SystemOfEquations
S = SystemOfEquations({'X': ({'X': 'a', 'Y': 'b'}, '∅'), 'Y': ({'Y': 'b'}, 'ε')})
steps = []
print(S.solve(steps=steps))
print("\\n".join(steps))"""),
            ("solve_for(variable=None)", "automata_extensions.regex.arden.SystemOfEquations.solve_for",
             DFA_MOD3 + """
print(A.to_equations().solve_for())"""),
        ],
    },
    # ==================================================================
    {
        "title": "Grammaires",
        "module": "automata_extensions.grammar.grammar",
        "intro": r"""Hiérarchie de Chomsky : \texttt{Grammar} (type 0),
\texttt{ContextSensitiveGrammar} (1), \texttt{ContextFreeGrammar} (2),
\texttt{RegularGrammar} (3). Les non-terminaux commencent par une majuscule ;
\texttt{ε} désigne le mot vide. L'analyse syntaxique calcule par point fixe les
couples $(X, i, j)$ tels que $X\Rightarrow^* w_i\cdots w_{j-1}$ (généralisation
de CYK qui accepte la récursivité à gauche et les $\varepsilon$-règles), puis
reconstruit un arbre.""",
        "entries": [
            ("tokenize(text)", "automata_extensions.grammar.grammar.tokenize",
             """from automata_extensions.grammar import tokenize
print(tokenize("aSb"), tokenize("A1 b A'"), tokenize("ε"))"""),
            ("Grammar(nonterminals, terminals, rules, start)", "automata_extensions.grammar.grammar.Grammar",
             """from automata_extensions.grammar import Grammar
G = Grammar({'S'}, {'a', 'b'}, {'S': ['aSb', 'ε']}, 'S')
print(G, G.rules)"""),
            ("Grammar.from_string(text, start=None, terminals=None)",
             "automata_extensions.grammar.grammar.Grammar.from_string",
             """from automata_extensions.grammar import Grammar
G = Grammar.from_string('''
S -> aSBC | aBC
CB -> BC
aB -> ab
bB -> bb
bC -> bc
cC -> cc''')
print(G.start, sorted(G.nonterminals), sorted(G.terminals))"""),
            ("productions(lhs)", "automata_extensions.grammar.grammar.Grammar.productions", ANBN + """
print(G.productions('S'))"""),
            ("is_context_free / is_right_linear / is_left_linear / is_regular / is_context_sensitive",
             "automata_extensions.grammar.grammar.Grammar.is_regular",
             """from automata_extensions.grammar import Grammar
G = Grammar.from_string("S -> Sa | b")
print(G.is_context_free(), G.is_right_linear(), G.is_left_linear(), G.is_regular(),
      G.is_context_sensitive())"""),
            ("chomsky_type()", "automata_extensions.grammar.grammar.Grammar.chomsky_type",
             """from automata_extensions.grammar import Grammar
for text in ["S -> aS | b", "S -> aSb | ε", "S -> aSBC | aBC\\nCB -> BC\\naB -> ab\\nbB -> bb\\nbC -> bc\\ncC -> cc"]:
    print(Grammar.from_string(text).chomsky_type())"""),
            ("derive(form)", "automata_extensions.grammar.grammar.Grammar.derive", ANBN + """
print(G.derive("aSb"))"""),
            ("generate(max_length)", "automata_extensions.grammar.grammar.Grammar.generate",
             """from automata_extensions.grammar import Grammar
G = Grammar.from_string("S -> aSBC | aBC\\nCB -> BC\\naB -> ab\\nbB -> bb\\nbC -> bc\\ncC -> cc")
print(G.generate(6))"""),
            ("ContextSensitiveGrammar", "automata_extensions.grammar.grammar.ContextSensitiveGrammar",
             """from automata_extensions.grammar import ContextSensitiveGrammar
try:
    ContextSensitiveGrammar.from_string("S -> a\\nSa -> ε")
except ValueError as e:
    print(e)"""),
        ],
    },
    # ==================================================================
    {
        "title": "Grammaires algébriques",
        "module": "automata_extensions.grammar.grammar",
        "intro": r"""Méthodes propres aux grammaires hors contexte : symboles utiles,
élimination des $\varepsilon$-règles et des règles unitaires, forme normale de
Chomsky, génération exacte, analyse syntaxique, dérivations gauche/droite et
traduction en automate à pile.""",
        "entries": [
            ("ContextFreeGrammar", "automata_extensions.grammar.grammar.ContextFreeGrammar", ANBN + """
print(G, G.accepts('aabb'))"""),
            ("nullable_nonterminals()", "automata_extensions.grammar.grammar.ContextFreeGrammar.nullable_nonterminals",
             """from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> AB\\nA -> a | ε\\nB -> b | ε")
print(sorted(G.nullable_nonterminals()))"""),
            ("productive_nonterminals() / accessible_nonterminals()",
             "automata_extensions.grammar.grammar.ContextFreeGrammar.productive_nonterminals",
             """from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> a | C\\nC -> Cc\\nD -> d")
print(sorted(G.productive_nonterminals()), sorted(G.accessible_nonterminals()))"""),
            ("reduce()", "automata_extensions.grammar.grammar.ContextFreeGrammar.reduce",
             """from automata_extensions.grammar import ContextFreeGrammar
G = ContextFreeGrammar.from_string("S -> a | C\\nC -> Cc\\nD -> d")
print(G.reduce())"""),
            ("remove_epsilon_rules()", "automata_extensions.grammar.grammar.ContextFreeGrammar.remove_epsilon_rules",
             ANBN + """
print(G.remove_epsilon_rules())"""),
            ("remove_unit_rules()", "automata_extensions.grammar.grammar.ContextFreeGrammar.remove_unit_rules",
             ARITH + """
print(E.remove_unit_rules())"""),
            ("is_cnf() / to_cnf()", "automata_extensions.grammar.grammar.ContextFreeGrammar.to_cnf", ANBN + """
C = G.to_cnf()
print(C)
print(G.is_cnf(), C.is_cnf(), C.generate(6) == G.generate(6))"""),
            ("generate(max_length)", "automata_extensions.grammar.grammar.ContextFreeGrammar.generate",
             ARITH + """
print(E.generate(3))"""),
            ("accepts(word)", "automata_extensions.grammar.grammar.ContextFreeGrammar.accepts", ARITH + """
print(E.accepts("(a+a)*a"), E.accepts("a+"))"""),
            ("parse(word)", "automata_extensions.grammar.grammar.ContextFreeGrammar.parse", ARITH + """
print(E.parse("a+a*a"))"""),
            ("leftmost_derivation(word) / rightmost_derivation(word)",
             "automata_extensions.grammar.grammar.ContextFreeGrammar.leftmost_derivation", ARITH + """
print(" => ".join(E.leftmost_derivation("a+a")))
print(" => ".join(E.rightmost_derivation("a+a")))"""),
            ("to_pda()", "automata_extensions.grammar.grammar.ContextFreeGrammar.to_pda", ANBN + """
P = G.to_pda()
print(type(P).__name__, P.accepts_input('aabb'), P.accepts_input('abb'))"""),
            ("RegularGrammar / to_nfa()", "automata_extensions.grammar.grammar.RegularGrammar.to_nfa",
             """from automata_extensions.grammar import RegularGrammar
G = RegularGrammar.from_string("S -> aS | bA\\nA -> bA | ε")
print(G.to_nfa().transition_table())"""),
            ("RegularGrammar.from_automaton(automaton)",
             "automata_extensions.grammar.grammar.RegularGrammar.from_automaton", DFA_ENONCE + """
from automata_extensions.grammar import RegularGrammar
print(RegularGrammar.from_automaton(A))"""),
        ],
    },
    # ==================================================================
    {
        "title": "Arbres de dérivation",
        "module": "automata_extensions.grammar.parse_tree",
        "tree_figure": True,
        "intro": r"""Un \texttt{ParseTree} se dessine en texte, en Graphviz ou en
LaTeX (\texttt{tikz-qtree}, comme ci-dessous), et permet de retrouver les
dérivations gauche et droite.""",
        "entries": [
            ("ParseTree, Node, Leaf", "automata_extensions.grammar.parse_tree.ParseTree",
             """from automata_extensions.grammar import ParseTree, Node, Leaf
t = ParseTree(Node('S', [Leaf('a'), Node('S', [Leaf('ε')]), Leaf('b')]))
print(t, t.word())"""),
            ("word() / height() / size()", "automata_extensions.grammar.parse_tree.ParseTree.word", ANBN + """
t = G.parse("aabb")
print(t.word(), t.height(), t.size())"""),
            ("draw()", "automata_extensions.grammar.parse_tree.ParseTree.draw", ANBN + """
print(G.parse("ab").draw())"""),
            ("to_dot() / svg(path=None)", "automata_extensions.grammar.parse_tree.ParseTree.to_dot", ANBN + """
t = G.parse("ab")
print(t.to_dot().splitlines()[3])
print(t.svg('arbre.svg')[:38])"""),
            ("to_tikz()", "automata_extensions.grammar.parse_tree.ParseTree.to_tikz", ANBN + """
print(G.parse("ab").to_tikz())"""),
            ("leftmost_derivation() / rightmost_derivation()",
             "automata_extensions.grammar.parse_tree.ParseTree.leftmost_derivation", ARITH + """
t = E.parse("a*a")
print(t.leftmost_derivation())
print(t.rightmost_derivation())"""),
        ],
    },
    # ==================================================================
    {
        "title": "L'interface Language",
        "module": "automata_extensions.language",
        "intro": r"""Réponse à la conception générale proposée par l'énoncé (§2.4) : on
manipule des \emph{langages}, l'automate n'étant qu'une représentation. Un
\texttt{Language} est stocké sous forme canonique (DFA minimal complet) ;
\texttt{==} est donc l'égalité des langages.""",
        "entries": [
            ("Language.from_regex / from_automaton / from_grammar / from_words / empty / universal",
             "automata_extensions.language.Language",
             """from automata_extensions import Language, Regex
from automata_extensions.grammar import RegularGrammar
L1 = Language.from_regex("a*b")
L2 = Language.from_automaton(Regex("a*b").to_nfa())
L3 = Language.from_grammar(RegularGrammar.from_string("S -> aS | b"))
print(L1 == L2 == L3, Language.from_words(["ab", "b"]), Language.empty("ab").is_empty(),
      Language.universal("ab").is_universal())"""),
            ("alphabet / accepts / contains / in", "automata_extensions.language.Language.accepts",
             """from automata_extensions import Language
L = Language.from_regex("(a|b)*abb")
print(sorted(L.alphabet), L.accepts("babb"), L.contains("ab"), "abb" in L)"""),
            ("enumerate(max_length)", "automata_extensions.language.Language.enumerate",
             """from automata_extensions import Language
print(Language.from_regex("a*b|ba").enumerate(3))"""),
            ("to_dfa / to_nfa / to_regex / to_cfg", "automata_extensions.language.Language.to_regex",
             """from automata_extensions import Language
L = Language.from_regex("(ab)*")
print(len(L.to_dfa().states), type(L.to_nfa()).__name__, L.to_regex())
print(L.to_cfg())"""),
            ("union | , intersection & , difference - , complement ~",
             "automata_extensions.language.Language.union",
             """from automata_extensions import Language
L1, L2 = Language.from_regex("a*b"), Language.from_regex("ab*")
print(L1 | L2, L1 & L2, (L1 - L2).enumerate(3), (~L1).accepts("ba"))"""),
            ("concatenate + , star, plus, reverse", "automata_extensions.language.Language.concatenate",
             """from automata_extensions import Language
a, b = Language.from_regex("a"), Language.from_regex("b")
print(a + b, (a + b).star(), a.plus(), (a + b).reverse())"""),
            ("shuffle(other)", "automata_extensions.language.Language.shuffle",
             """from automata_extensions import Language
print(Language.from_regex("ab").shuffle(Language.from_regex("c")).enumerate(3))"""),
            ("quotient_left / quotient_right", "automata_extensions.language.Language.quotient_left",
             """from automata_extensions import Language
L = Language.from_regex("abc|abd")
print(L.quotient_left("ab").enumerate(2), L.quotient_right("c").enumerate(3))"""),
            ("is_empty / is_finite / is_universal / cardinality / len",
             "automata_extensions.language.Language.cardinality",
             """from automata_extensions import Language
L = Language.from_regex("(a|b)(a|b)")
print(L.is_empty(), L.is_finite(), L.is_universal(), L.cardinality(), len(L))"""),
            ("== , <= , < , issubset, isdisjoint", "automata_extensions.language.Language.issubset",
             """from automata_extensions import Language
L = Language.from_regex("ab")
print(L == Language.from_regex("a(b)"), L <= Language.from_regex("a*b*"),
      L.issubset("a*b*"), L.isdisjoint("b+"))"""),
        ],
    },
    # ==================================================================
    {
        "title": "Automates à pile",
        "module": "automata_extensions.pda",
        "intro": r"""Les automates à pile d'automata-lib sont étendus d'une trace qui
affiche, à chaque étape, l'état, le reste du mot et le contenu de la pile
(sommet à gauche).""",
        "entries": [
            ("ExtendedDPDA / ExtendedNPDA", "automata_extensions.pda.ExtendedDPDA",
             """from automata_extensions import ExtendedDPDA
P = ExtendedDPDA(states={'q0', 'q1', 'q2', 'q3'}, input_symbols={'a', 'b'}, stack_symbols={'0', '1'},
                 transitions={'q0': {'a': {'0': ('q1', ('1', '0'))}},
                              'q1': {'a': {'1': ('q1', ('1', '1'))}, 'b': {'1': ('q2', '')}},
                              'q2': {'b': {'1': ('q2', '')}, '': {'0': ('q3', ('0',))}}},
                 initial_state='q0', initial_stack_symbol='0', final_states={'q3'},
                 acceptance_mode='final_state')    # a^n b^n, n ≥ 1
print(P.accepts_input('aabb'), P.accepts_input('aab'))"""),
            ("trace(word)", "automata_extensions.pda.PDATraceMixin.trace", ANBN + """
print(G.to_pda().trace("ab")[:3])"""),
            ("trace_str(word)", "automata_extensions.pda.PDATraceMixin.trace_str", ANBN + """
print(G.to_pda().trace_str("ab"))"""),
        ],
    },
    # ==================================================================
    {
        "title": "Générateur d'exercices",
        "module": "automata_extensions.exercises",
        "intro": r"""Génération reproductible (même graine, même exercice) d'exercices
corrigés : minimisation, déterminisation, regex vers automate, automate vers
regex, équivalence avec contre-exemple.""",
        "entries": [
            ("random_dfa(n_states, alphabet, seed, ...)",
             "automata_extensions.exercises.random_dfa",
             """from automata_extensions import random_dfa
A = random_dfa(4, seed=1)
print(A.transition_table())"""),
            ("random_nfa(n_states, alphabet, seed, ...)",
             "automata_extensions.exercises.random_nfa",
             """from automata_extensions import random_nfa
print(random_nfa(3, seed=2).transition_table())"""),
            ("random_regex(depth=3, alphabet='ab', seed=None)", "automata_extensions.exercises.random_regex",
             """from automata_extensions.exercises import random_regex
print([str(random_regex(seed=s)) for s in range(3)])"""),
            ("generate_exercise(kind, seed=None, size=5) / Exercise",
             "automata_extensions.exercises.generate_exercise",
             """from automata_extensions import generate_exercise
ex = generate_exercise("equivalence", seed=2)
print(ex.statement)
print("Corrigé :", ex.solution_text)"""),
        ],
    },
    # ==================================================================
    {
        "title": "Utilitaires",
        "module": "automata_extensions._utils",
        "intro": r"""Fonctions internes partagées par tous les modules.""",
        "entries": [
            ("state_sort_key / sorted_states", "automata_extensions._utils.state_sort_key",
             """from automata_extensions._utils import sorted_states
print(sorted_states({'q1', 2, frozenset({'a'}), ('p', 1), 'q0'}))"""),
            ("fresh_state(existing, base='puits')", "automata_extensions._utils.fresh_state",
             """from automata_extensions._utils import fresh_state
print(fresh_state({'q0'}), fresh_state({'puits', 'puits_1'}))"""),
            ("format_state / format_word / format_symbol", "automata_extensions._utils.format_state",
             """from automata_extensions._utils import format_state, format_word, format_symbol
print(format_state(frozenset({'q1', 'q0'})), format_state(('p', 1)), format_word(''), format_symbol(''))"""),
            ("build_dfa / build_nfa", "automata_extensions.fa._build.build_dfa",
             """from automata_extensions.fa._build import build_dfa, build_nfa
D = build_dfa({0, 1}, {'a'}, [(0, 'a', 1)], 0, {1})
N = build_nfa({0, 1}, {'a'}, [(0, '', 1), (0, 'a', 0)], 0, {1})
print(type(D).__name__, D.allow_partial, type(N).__name__, N.accepts('aa'))"""),
        ],
    },
]

# Correspondance cahier des charges -> méthodes (tableau récapitulatif du PDF)
ALGORITHMS = [
    (1, "Parcours en profondeur (itératif, récursif)", "dfs_iterative, dfs_recursive, dfs"),
    (2, "Parcours en largeur", "bfs, bfs_levels, shortest_paths"),
    (3, "États accessibles", "accessible_states"),
    (4, "Test d'accessibilité d'un état", "is_accessible"),
    (5, "États co-accessibles", "coaccessible_states"),
    (6, "Test de co-accessibilité", "is_coaccessible"),
    (7, "États utiles", "useful_states"),
    (8, "Émondage", "trim"),
    (9, "Test « émondé »", "is_trim"),
    (10, "Composantes fortement connexes (Tarjan)", "strongly_connected_components"),
    (11, "Existence d'un cycle", "has_cycle"),
    (12, "Cycle à partir d'un état", "has_cycle_from"),
    (13, "Langage vide", "is_empty"),
    (14, "Langage infini", "is_finite, is_infinite"),
    (15, "Reconnaissance d'un mot", "accepts"),
    (16, "Trace d'exécution", "run, trace, animate"),
    (17, "États atteignables depuis un état", "reachable_from, successors_of"),
    (18, "Prédécesseurs d'un état", "predecessors_of"),
    (19, "Sous-automate induit", "induced_subautomaton"),
    (20, "Test de complétude", "is_complete"),
    (21, "Complétion", "complete"),
    (22, "Complément", "complement, ~"),
    (23, "Produit cartésien (paresseux)", "product"),
    (24, "Inclusion de langages", "language_subset"),
    (25, "Égalité de langages", "language_equals, is_equivalent"),
    (26, "Isomorphisme", "isomorphism, is_isomorphic"),
    (27, "Langage préfixe clos", "is_prefix_closed"),
    (28, "Plus grand sous-langage préfixe clos", "largest_prefix_closed_sublanguage"),
    (29, "États distinguables", "distinguishable_pairs, distinguishing_suffixes"),
    (30, "Classes de Myhill–Nerode (états)", "equivalence_classes, moore_steps"),
    (31, "Test de minimalité", "is_minimal"),
    (32, "Minimisation", "minimize"),
    (33, "Test de déterminisme", "is_deterministic"),
    (34, "ε-fermeture", "epsilon_closure"),
    (35, "Déterminisation", "determinize, to_dfa"),
    (36, "Renversement", "reverse"),
    (37, "Suppression des ε", "remove_epsilon"),
    (38, "Langage universel", "is_universal"),
    (39, "Élimination des états d'un ε-AFN normalisé", "normalized, state_elimination"),
    (40, "Export DOT", "to_dot, graph"),
    (41, "Export SVG / PDF / TikZ", "svg, pdf, png, to_tikz, latex"),
    (42, "Union", "union, |"),
    (43, "Intersection", "intersection, &"),
    (44, "Différence", "difference, -, symmetric_difference"),
    (45, "Concaténation", "concatenate"),
    (46, "Étoile de Kleene", "kleene_star, star, plus"),
    (47, "Quotient à gauche", "quotient_left"),
    (48, "Quotient à droite", "quotient_right"),
    (49, "Dérivées de Brzozowski", "Regex.derivative, Regex.to_dfa"),
    (50, "Automate de Brzozowski", "brzozowski, reverse_determinize"),
    (51, "Regex → NFA (Thompson)", "Regex.to_nfa (et to_glushkov_nfa)"),
    (52, "NFA → DFA", "determinize, to_dfa"),
    (53, "DFA → regex (élimination)", "to_regex('elimination')"),
    (54, "DFA → regex (Arden)", "to_regex('arden'), to_equations"),
    (55, "Automate ↔ grammaire régulière", "to_grammar, to_left_grammar, RegularGrammar.to_nfa"),
    (56, "Arbres de dérivation", "ContextFreeGrammar.parse, ParseTree"),
    (57, "Lemme d'Arden", "arden"),
    (58, "Systèmes d'équations", "SystemOfEquations.solve"),
    (59, "Classes de Myhill–Nerode (langage)", "nerode_classes"),
    (60, "Automate résiduel", "residuals, residual_automaton"),
    (61, "Morphismes d'automates", "is_morphism, find_morphism, quotient_by"),
    (62, "Monoïde syntaxique", "syntactic_monoid, transition_monoid"),
]


def all_examples():
    """(identifiant, titre, code) pour chaque exemple, dans l'ordre du PDF."""
    out = []
    n = 0
    for section in SECTIONS:
        for title, _obj, code in section["entries"]:
            n += 1
            out.append((n, title, code))
    return out
