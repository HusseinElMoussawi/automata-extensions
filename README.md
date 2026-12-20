# automata-extensions

**Extension pédagogique de la bibliothèque Python [automata-lib](https://github.com/caleb531/automata)** : les 62 algorithmes classiques de la théorie des langages (automates, expressions rationnelles, grammaires, monoïdes), ajoutés sans modifier la bibliothèque d'origine.

![Python](https://img.shields.io/badge/python-%E2%89%A5%203.10-blue)
![automata-lib](https://img.shields.io/badge/automata--lib-9.2.0-informational)
![tests](https://img.shields.io/badge/tests-pytest%20%E2%9C%94-brightgreen)
![couverture](https://img.shields.io/badge/couverture-97%25-brightgreen)
![licence](https://img.shields.io/badge/licence-MIT-green)

<p align="center">
  <img src="docs/img/execution.gif" alt="Exécution animée du DFA minimal de (a|b)*abb sur le mot babb" width="560">
</p>

| Ressource | Contenu |
|---|---|
| 📘 **Documentation complète (PDF)** | [`docs/documentation.pdf`](docs/documentation.pdf) : toutes les fonctions et classes (plus de 180 entrées), chacune avec un exemple exécutable et sa sortie |
| 📓 **Notebooks de démonstration** | [`notebooks/`](notebooks/) : 4 notebooks construits à partir d'exercices de TD |
| 🎬 **Vidéo de présentation** | YouTube : (https://www.youtube.com/watch?v=8xBdH0BJc9E) · copie : [Releases du dépôt](../../releases) |

---

## Sommaire

1. [Présentation](#présentation)
2. [Fonctionnalités](#fonctionnalités)
3. [Installation](#installation)
4. [Démarrage rapide](#démarrage-rapide)
5. [Exemples d'usage courant](#exemples-dusage-courant)
6. [Architecture](#architecture)
7. [Tests et qualité](#tests-et-qualité)
8. [Licence et attribution](#licence-et-attribution)

---

## Présentation

automata-lib sait déjà simuler des automates finis, des automates à pile et des machines de Turing. Il lui manque cependant une grande partie de ce qu'on voit en cours de théorie des langages : parcours et émondage, relations entre langages, élimination des états, lemme d'Arden, dérivées de Brzozowski, grammaires et arbres de dérivation, monoïde syntaxique, etc.

**automata-extensions** ajoute ces algorithmes en respectant trois principes :

- **ne jamais modifier automata-lib** : tout passe par héritage multiple et *mixins*, et les classes d'origine (`DFA`, `NFA`, `GNFA`) restent utilisables telles quelles ;
- **immuabilité** : aucune méthode ne modifie l'automate ; chaque transformation renvoie un nouvel objet, ce qui permet de composer les appels : `dfa.trim().minimize().to_regex()` ;
- **algorithmes pédagogiques** : des implémentations proches des démonstrations du cours plutôt que des optimisations obscures. Chaque méthode a une docstring qui donne le principe et la **complexité**.

## Fonctionnalités

Les **62 algorithmes** du cahier des charges sont implémentés (voir le tableau récapitulatif dans la [documentation PDF](docs/documentation.pdf)).

| Niveau | Domaine | Méthodes principales |
|---|---|---|
| 1 | Parcours de graphe | `dfs_iterative`, `dfs_recursive`, `bfs_levels`, `strongly_connected_components` (Tarjan), `has_cycle`, `has_cycle_from` |
| 1 | Analyse des états | `accessible_states`, `coaccessible_states`, `useful_states`, `trim`, `is_trim`, `induced_subautomaton` |
| 1 | Décisions | `is_empty`, `is_finite`, `is_universal`, `is_complete`, `is_deterministic`, `is_prefix_closed`, `accepts` |
| 1 | Transformations | `complete`, `complement`, `determinize`, `remove_epsilon`, `reverse`, `epsilon_closure`, `largest_prefix_closed_sublanguage` |
| 1 | Minimisation | `moore_steps`, `distinguishing_suffixes` (paires + mot témoin), `equivalence_classes`, `is_minimal`, `minimize` |
| 1 | Relations | `product`, `language_subset`, `language_equals`, `language_disjoint`, `is_isomorphic`, `distinguishing_word` (contre-exemple) |
| 1 | Simulation et visualisation | `run` (trace), `animate` (HTML), `to_dot`, `svg`, `pdf`, `png`, `to_tikz`, `latex`, `transition_table` |
| 2 | Opérations rationnelles | `union`, `intersection`, `difference`, `concatenate`, `kleene_star`, `quotient_left`, `quotient_right` |
| 2 | Expressions rationnelles | classe `Regex` : AST, `simplify`, `derivative` (Brzozowski), `firstpos`/`followpos`, `to_nfa` (Thompson), `to_glushkov_nfa`, `to_dfa` (directe) |
| 2 | Automate → regex | `state_elimination` (pas à pas), `to_regex('elimination' \| 'arden' \| 'library')`, `brzozowski` |
| 3 | Grammaires | `Grammar`, `ContextFreeGrammar`, `RegularGrammar` : `parse` (arbres), dérivations gauche/droite, forme normale de Chomsky, `to_pda`, `to_grammar` |
| 3 | Équations | `arden`, `SystemOfEquations.solve` (avec les étapes) |
| 3 | Algèbre | `nerode_classes`, `residual_automaton`, `find_morphism`, `quotient_by`, `syntactic_monoid` (apériodicité / langages sans étoile) |

**En plus du cahier des charges :**

- l'interface **`Language`** proposée au §2.4 de l'énoncé (on manipule des langages, l'automate n'est qu'une représentation), avec `shuffle` ;
- un **contre-exemple** (plus court mot qui distingue deux automates non équivalents) ;
- l'**animation HTML** pas à pas ;
- les **traces d'automates à pile** (contenu de la pile à chaque étape) ;
- un **générateur d'exercices corrigés** (minimisation, déterminisation, conversions, équivalence).

## Installation

**Prérequis**

| Outil | Version | Rôle |
|---|---|---|
| Python | ≥ 3.10 (testé avec 3.11 et 3.13) | exigence d'automata-lib 9.2.0 |
| automata-lib | **9.2.0** (version figée) | bibliothèque étendue |
| Graphviz | toute version récente | images SVG/PDF/PNG, animation, disposition TikZ |
| graphviz (paquet Python) | ≥ 0.20 | méthode `graph()` (affichage Jupyter) |

Pour installer Graphviz (le programme `dot`) :

```bash
winget install Graphviz.Graphviz     # Windows (puis ajouter C:\Program Files\Graphviz\bin au PATH)
brew install graphviz                # macOS
sudo apt install graphviz            # Debian / Ubuntu
```

Pour installer l'extension :

```bash
git clone https://github.com/HusseinElMoussawi/automata-extensions.git
cd automata-extensions
python -m pip install -r requirements.txt
python -m pip install -e .
python -m pytest                     # vérifie que tout fonctionne
```

> Le paquet `pygraphviz` (extra `visual` d'automata-lib), souvent difficile à installer sous Windows, **n'est pas nécessaire** : l'extension génère elle-même le DOT et appelle `dot`.

## Démarrage rapide

```python
from automata_extensions.fa import ExtendedDFA

dfa = ExtendedDFA(
    states={'q0', 'q1', 'q2'},
    input_symbols={'a', 'b'},
    transitions={'q0': {'a': 'q1'}, 'q1': {'b': 'q2'}, 'q2': {'a': 'q2'}},
    initial_state='q0',
    final_states={'q2'},
)

dfa.accessible_states()     # frozenset({'q0', 'q1', 'q2'})
print(dfa.run("aba"))       # q0 --a--> q1 --b--> q2 --a--> q2  ⇒ accepté
print(dfa.to_regex())       # aba*
```

`ExtendedDFA` *est* un `DFA` d'automata-lib : toutes ses méthodes d'origine restent disponibles (`minify`, `accepts_input`, opérateurs `|`, `&`, `~`...). Comme la table de transitions de cet exemple est incomplète, l'extension en déduit qu'il s'agit d'un DFA partiel (`allow_partial=True`), sans qu'il faille le préciser.

## Exemples d'usage courant

### Déterminiser puis minimiser

```python
from automata_extensions.fa import ExtendedNFA

nfa = ExtendedNFA(
    states={0, 1, 2, 3}, input_symbols={'a', 'b'},
    transitions={0: {'a': {0, 1}, 'b': {0}}, 1: {'b': {2}}, 2: {'b': {3}}},
    initial_state=0, final_states={3},
)                                          # (a|b)*abb
dfa = nfa.determinize().relabel()          # construction des sous-ensembles
print(dfa.transition_table())
for i, partition in enumerate(dfa.moore_steps()):
    print(i, partition)                    # étapes de l'algorithme de Moore
dfa.minimize().is_isomorphic(nfa.brzozowski().complete())   # True
```

| NFA | DFA minimal |
|---|---|
| ![NFA](docs/img/nfa_abb.svg) | ![DFA minimal](docs/img/dfa_abb_minimal.svg) |

### Comparer deux automates et obtenir un contre-exemple

```python
from automata_extensions import Regex

a = Regex("(ab)*").to_dfa()
b = Regex("(a|b)*").to_dfa()
a.language_subset(b)          # True
a.language_equals(b)          # False
a.distinguishing_word(b)      # 'a'   (plus court mot qui les distingue)
```

### Automate → expression rationnelle (trois méthodes)

```python
from automata_extensions.fa import ExtendedDFA

mod3 = ExtendedDFA(states={0, 1, 2}, input_symbols={'a', 'b'},
                   transitions={0: {'a': 1, 'b': 0}, 1: {'a': 2, 'b': 1}, 2: {'a': 0, 'b': 2}},
                   initial_state=0, final_states={0})       # nombre de a multiple de 3

regex, steps = mod3.state_elimination()        # élimination des états, pas à pas
print(mod3.to_equations())                     # système X_q = Σ a·X_p + ε
print(mod3.to_regex("arden"))                  # (ab*ab*a|b)*
```

### Expressions rationnelles : dérivées de Brzozowski

```python
from automata_extensions import Regex

r = Regex("(a|b)*abb")
r.derivative("a")           # Regex('(a|b)*abb|bb')
r.accepts("babb")           # True
print(r.ast_tree())         # arbre de syntaxe abstraite
r.to_dfa()                  # automate des dérivées : chaque état EST une expression
```

![Automate des dérivées](docs/img/automate_des_derivees.svg)

### Grammaires et arbres de dérivation

```python
from automata_extensions import ContextFreeGrammar

g = ContextFreeGrammar.from_string("""
E -> E+T | T
T -> T*F | F
F -> (E) | a
""")
tree = g.parse("a+a*a")
print(tree.draw())
print(" ⇒ ".join(g.leftmost_derivation("a+a")))
print(g.to_cnf())                                   # forme normale de Chomsky
print(ContextFreeGrammar.from_string("S -> aSb | ε").to_pda().trace_str("ab"))
```

<p align="center"><img src="docs/img/arbre_derivation.svg" alt="Arbre de dérivation de a+a*a" width="300"></p>

### Manipuler des langages

```python
from automata_extensions import Language

L1, L2 = Language.from_regex("a*b"), Language.from_regex("ab*")
L1 & L2                         # Language('ab')
(L1 | L2).enumerate(3)          # ['a', 'b', 'ab', 'aab', 'abb']
Language.from_regex("ab").shuffle(Language.from_regex("c")).enumerate(3)
# ['abc', 'acb', 'cab']
Language.from_regex("(ab)*").to_dfa().syntactic_monoid().is_aperiodic()   # True : sans étoile
```

### Visualiser et exporter

```python
dfa.svg("automate.svg")            # image
dfa.pdf("automate.pdf")
print(dfa.to_tikz())               # code TikZ pour un rapport LaTeX
dfa.animate("abba", "anim.html")   # animation pas à pas, à ouvrir dans un navigateur
dfa                                # dans Jupyter : affichage graphique automatique
```

## Architecture

```
automata_extensions/
├── fa/
│   ├── base.py              ExtendedFA = tous les mixins + FA (automata-lib)
│   ├── dfa.py, nfa.py, gnfa.py   ExtendedDFA(ExtendedFA, DFA), ExtendedNFA, ExtendedGNFA
│   └── mixins/              un fichier par famille d'algorithmes
│       ├── parcours.py        DFS, BFS, Tarjan, cycles
│       ├── analyse.py         accessibilité, émondage, décisions, ε-fermeture
│       ├── transformations.py complétion, complément, déterminisation, produit, opérations, quotients
│       ├── minimisation.py    Moore, paires distinguables, minimisation
│       ├── relations.py       inclusion, égalité, isomorphisme, contre-exemples
│       ├── conversions.py     DFA/NFA/GNFA, élimination des états, Arden
│       ├── grammaire.py       automate ↔ grammaire régulière
│       ├── algebre.py         Myhill–Nerode, résiduels, morphismes, monoïdes
│       ├── simulation.py      traces, animation HTML
│       └── visualisation.py   DOT, SVG, PDF, PNG, TikZ, table de transitions
├── regex/                   Regex (AST, dérivées, positions), parser, Arden
├── grammar/                 Grammar, ContextFreeGrammar, RegularGrammar, ParseTree
├── pda/                     ExtendedDPDA, ExtendedNPDA (traces)
├── language.py              interface Language
└── exercises.py             générateur d'exercices
```

- **Héritage + mixins** (méthode recommandée par l'énoncé, §3.2) : les mixins ne définissent ni `__init__` ni état (`__slots__ = ()`) et sont placés **avant** la classe d'automata-lib dans l'ordre de résolution des méthodes (MRO).
- **Un seul niveau générique** : 95 % des algorithmes sont écrits une seule fois dans `ExtendedFA`, sur une représentation commune « liste d'arcs » `(p, a, q)` (`a == ''` pour ε). Ils fonctionnent donc à la fois sur les DFA, les NFA et (pour les algorithmes de graphe) les GNFA.
- **Compatibilité** : les méthodes qui existent déjà dans automata-lib (`union`, `complement`, `reverse`…) sont redéfinies avec la même signature et la même sémantique ; les opérateurs `|`, `&`, `-` et `~` continuent donc de fonctionner. Les autres méthodes d'origine sont conservées sans changement.
- **Types de retour** : des objets de la bibliothèque (`ExtendedDFA`, `ExtendedNFA`, `Regex`, `RegularGrammar`…), jamais de simples chaînes ; les ensembles d'états sont des `frozenset`.

## Tests et qualité

```bash
python -m pytest                                   # plus de 800 tests
python -m pytest --cov=automata_extensions         # couverture : 97 %
flake8                                             # PEP 8 (lignes ≤ 100 caractères)
```

- Chaque algorithme est testé sur un **cas nominal**, un **cas limite**, un **langage vide**, un automate **à un état**, des **états inaccessibles** et des **états puits**.
- Les résultats sont comparés à un **oracle** : énumération de tous les mots courts et/ou implémentation de référence d'automata-lib. Des **tests aléatoires** (graines fixées) couvrent des centaines d'automates.
- Chaque **exemple de la documentation PDF** est exécuté par `tests/test_doc_examples.py` : la documentation ne peut pas devenir fausse sans que les tests échouent.

Pour régénérer les livrables :

```bash
python tools/build_doc.py         # docs/documentation.pdf + docs/exemples/*.py (XeLaTeX requis)
python tools/build_notebooks.py   # notebooks exécutés
python tools/build_assets.py      # images du README
```

## Licence et attribution

Ce projet est distribué sous **licence MIT** (voir [`LICENSE`](LICENSE)).

Il étend **[automata-lib](https://github.com/caleb531/automata)**, © 2016-2025 **Caleb Evans** et contributeurs, également sous licence MIT. La licence d'origine et son avis de copyright sont reproduits dans le fichier `LICENSE`. automata-lib n'est pas modifiée : elle est installée comme dépendance (`automata-lib==9.2.0`).

Projet réalisé par **Hussein El Moussawi** dans le cadre du cours de théorie des langages (L2 Informatique, Université Grenoble Alpes, 2026).
