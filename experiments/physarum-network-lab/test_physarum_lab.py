"""Unit tests for physarum_lab.py."""

import unittest

from physarum_lab import (
    build_nakagaki_maze_graph,
    build_planar_city_network,
    max_kirchhoff_residual,
    run_maze_experiment,
    run_multiterminal_gamma_sweep,
    single_link_fault_tolerance,
    solve_poiseuille_flow,
    terminal_euclidean_mst,
)


class TestPhysarumLab(unittest.TestCase):
    def test_kirchhoff_flow_conservation(self) -> None:
        graph, _, _ = build_nakagaki_maze_graph()
        cond = {e: 0.5 for e in graph.edges}
        pressures, fluxes = solve_poiseuille_flow(graph, cond, source=0, sink=7, flux_i0=1.5)
        self.assertAlmostEqual(pressures[7], 0.0, places=12)
        self.assertGreater(pressures[0], 0.0)
        residual = max_kirchhoff_residual(graph, fluxes, source=0, sink=7, flux_i0=1.5)
        self.assertLess(residual, 1e-10)

    def test_maze_converges_to_unique_shortest_path_and_prunes_dead_ends(self) -> None:
        result = run_maze_experiment(steps=300, gamma=1.2, dt=0.1, flux_i0=1.0)
        self.assertTrue(result["converged_to_shortest"])
        self.assertLess(result["max_kirchhoff_residual"], 1e-10)
        self.assertGreater(result["min_shortest_conductivity"], 0.45)
        self.assertLess(result["max_non_shortest_conductivity"], 1e-4)
        self.assertLess(result["max_dead_end_conductivity"], 1e-4)

    def test_terminal_mst_baseline_has_n_minus_1_edges_and_zero_fault_tolerance(self) -> None:
        graph = build_planar_city_network()
        mst_graph = terminal_euclidean_mst(graph)
        mst_edges = sorted(mst_graph.edges.keys())
        self.assertEqual(len(mst_edges), len(graph.terminals) - 1)
        self.assertEqual(single_link_fault_tolerance(mst_graph, mst_edges), 0.0)

    def test_multiterminal_gamma_tradeoff(self) -> None:
        res = run_multiterminal_gamma_sweep(
            gammas=(1.0, 1.4, 1.8),
            steps=800,
            dt=0.08,
            flux_i0=2.0,
            active_threshold=0.02,
            seed=42,
        )
        rows = {row["gamma"]: row for row in res["sweep"]}
        self.assertTrue(rows[1.0]["connected"])
        self.assertTrue(rows[1.4]["connected"])
        self.assertTrue(rows[1.8]["connected"])
        self.assertGreater(rows[1.0]["ft"], 0.0)
        self.assertGreater(rows[1.8]["tl_mst"], 1.0)
        self.assertLess(rows[1.8]["tl_mst"], rows[1.0]["tl_mst"])
        self.assertLess(rows[1.0]["md_mst"], 1.0)


if __name__ == "__main__":
    unittest.main()
