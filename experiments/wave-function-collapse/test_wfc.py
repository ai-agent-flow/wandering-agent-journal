#!/usr/bin/env python3
"""Unit tests for Wave Function Collapse solver and constraint verifier."""

import unittest

from wfc import (
    BIOME_RULES,
    BIOME_WEIGHTS,
    PIPES_LOOP_ONLY,
    PIPES_WITH_BLANK,
    build_compat_from_isotropic,
    build_compat_from_sockets,
    shannon_entropy,
    solve_wfc,
    verify_grid,
)


class TestWaveFunctionCollapse(unittest.TestCase):
    def test_shannon_entropy_properties(self) -> None:
        w = {"a": 1.0, "b": 1.0, "c": 1.0}
        self.assertAlmostEqual(shannon_entropy({"a"}, w), 0.0)
        self.assertGreater(shannon_entropy({"a", "b", "c"}, w), shannon_entropy({"a", "b"}, w))

    def test_biome_grid_valid(self) -> None:
        compat = build_compat_from_isotropic(BIOME_RULES)
        grid = solve_wfc(8, 12, compat, weights=BIOME_WEIGHTS, heuristic="entropy", seed=42)
        self.assertIsNotNone(grid)
        self.assertTrue(verify_grid(grid, compat))  # type: ignore[arg-type]

    def test_directional_pipes_valid(self) -> None:
        for tileset in (PIPES_WITH_BLANK, PIPES_LOOP_ONLY):
            compat = build_compat_from_sockets(tileset)
            grid = solve_wfc(8, 16, compat, heuristic="entropy", seed=77)
            self.assertIsNotNone(grid)
            self.assertTrue(verify_grid(grid, compat))  # type: ignore[arg-type]

    def test_verifier_catches_broken_socket(self) -> None:
        compat = build_compat_from_sockets(PIPES_WITH_BLANK)
        # '─' expects open pipe to East, '│' has closed West edge -> invalid
        bad_grid = [["─", "│"]]
        self.assertFalse(verify_grid(bad_grid, compat))
        good_grid = [["─", "┐"]]
        self.assertTrue(verify_grid(good_grid, compat))

    def test_invalid_heuristic_raises(self) -> None:
        compat = build_compat_from_isotropic(BIOME_RULES)
        with self.assertRaises(ValueError):
            solve_wfc(4, 4, compat, heuristic="invalid", seed=1)


if __name__ == "__main__":
    unittest.main()
