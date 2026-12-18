"""Tests des parcours de graphe (algorithmes 1, 2, 10, 11, 12, 17, 18)."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


class TestDFS:
    def test_dfs_iterative_equals_recursive(self, library_examples):
        for fa in library_examples:
            assert fa.dfs_iterative() == fa.dfs_recursive()

    def test_dfs_order(self, dfa_inaccessible):
        # q0 -> q1 (a), q0 -> q2 (b) : q1 est exploré en premier
        assert dfa_inaccessible.dfs() == ["q0", "q1", "q2"]

    def test_dfs_from_state(self, dfa_inaccessible):
        assert dfa_inaccessible.dfs("q3") == ["q3", "q0", "q1", "q2"]

    def test_dfs_recursive_flag(self, dfa_enonce):
        assert dfa_enonce.dfs(recursive=True) == ["q0", "q1", "q2"]

    def test_dfs_unknown_state(self, dfa_enonce):
        with pytest.raises(ValueError):
            dfa_enonce.dfs("zz")

    def test_dfs_single_state(self, dfa_single):
        assert dfa_single.dfs() == ["s"]


class TestBFS:
    def test_bfs_levels(self, dfa_inaccessible):
        assert dfa_inaccessible.bfs_levels() == [["q0"], ["q1", "q2"]]

    def test_bfs_flat(self, dfa_inaccessible):
        assert dfa_inaccessible.bfs() == ["q0", "q1", "q2"]

    def test_bfs_nfa_eps(self, nfa_eps):
        assert nfa_eps.bfs_levels() == [[0], [1], [2], [3], [4]]

    def test_shortest_paths(self, nfa_eps):
        assert nfa_eps.shortest_paths() == {0: "", 1: "", 2: "a", 3: "ab", 4: "abb"}


class TestReachability:
    def test_reachable_from(self, dfa_inaccessible):
        assert dfa_inaccessible.reachable_from("q1") == {"q1"}
        assert dfa_inaccessible.reachable_from("q3") == {"q0", "q1", "q2", "q3"}

    def test_successors(self, dfa_inaccessible):
        assert dfa_inaccessible.successors_of("q0") == {"q1", "q2"}

    def test_predecessors_direct(self, dfa_inaccessible):
        assert dfa_inaccessible.predecessors_of("q1") == {"q0", "q1", "q3"}

    def test_predecessors_transitive(self, dfa_inaccessible):
        assert dfa_inaccessible.predecessors_of("q0", transitive=True) == {"q0", "q3"}

    def test_predecessors_none(self, dfa_inaccessible):
        assert dfa_inaccessible.predecessors_of("q3") == frozenset()


class TestSCC:
    def test_scc_two_components(self, nfa_two_components):
        comps = nfa_two_components.strongly_connected_components()
        assert set(comps) == {frozenset({"A", "B"}), frozenset({"C", "D"})}
        # ordre topologique inverse : {C, D} (puits) avant {A, B}
        assert comps.index(frozenset({"C", "D"})) < comps.index(frozenset({"A", "B"}))

    def test_scc_partition(self, library_examples):
        for fa in library_examples:
            comps = fa.strongly_connected_components()
            assert set().union(*comps) == set(fa.states)
            assert sum(len(c) for c in comps) == len(fa.states)

    def test_scc_cycle(self, dfa_mod3):
        assert dfa_mod3.strongly_connected_components() == [frozenset({0, 1, 2})]

    def test_scc_matches_networkx(self, library_examples):
        import networkx as nx

        for fa in library_examples:
            g = nx.DiGraph()
            g.add_nodes_from(fa.states)
            g.add_edges_from((p, q) for p, _a, q in fa.edges())
            expected = {frozenset(c) for c in nx.strongly_connected_components(g)}
            assert set(fa.strongly_connected_components()) == expected


class TestCycles:
    def test_has_cycle_true(self, dfa_mod3):
        assert dfa_mod3.has_cycle()

    def test_self_loop_is_cycle(self, dfa_enonce):
        assert dfa_enonce.has_cycle()

    def test_has_cycle_false(self, dfa_finite):
        assert not dfa_finite.has_cycle()

    def test_has_cycle_from(self, dfa_inaccessible):
        assert dfa_inaccessible.has_cycle_from("q0")  # boucles sur q1, q2

    def test_has_cycle_from_restricted(self):
        nfa = ExtendedNFA(states={0, 1, 2, 3}, input_symbols={"a"},
                          transitions={0: {"a": {1}}, 2: {"a": {3}}, 3: {"a": {2}}},
                          initial_state=0, final_states={1})
        assert nfa.has_cycle()
        assert not nfa.has_cycle_from(0)
        assert nfa.has_cycle_from(2)

    def test_long_chain_no_recursion_error(self):
        n = 3000
        dfa = ExtendedDFA(states=set(range(n)), input_symbols={"a"},
                          transitions={i: {"a": i + 1} for i in range(n - 1)},
                          initial_state=0, final_states={n - 1})
        assert not dfa.has_cycle()
        assert len(dfa.strongly_connected_components()) == n
        assert len(dfa.dfs_iterative()) == n
