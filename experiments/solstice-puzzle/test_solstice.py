"""Unit tests for the SOLSTICE 6x6 logic puzzle solver and generator."""

import unittest

from solstice import (
    generate_minimal_puzzle,
    is_valid_complete_grid,
    solve_solstice,
)


class TestSolsticePuzzle(unittest.TestCase):
    def test_three_published_puzzles_are_unique_and_minimal(self) -> None:
        for seed, budget in [(101, 18), (202, 15), (309, 13)]:
            puzzle = generate_minimal_puzzle(size=6, seed=seed, target_max_clues=budget)
            sols = solve_solstice(puzzle.size, puzzle.clues, puzzle.anchors, limit=2)
            self.assertEqual(len(sols), 1, f"Seed {seed} must have exactly 1 solution")
            self.assertEqual(sols[0], puzzle.solution)
            self.assertTrue(
                is_valid_complete_grid(
                    [list(row) for row in puzzle.solution],
                    puzzle.clues,
                    puzzle.anchors,
                )
            )
            # Verify strict minimality: removing any single clue yields >1 solution
            for pos in puzzle.clues:
                reduced = dict(puzzle.clues)
                reduced.pop(pos)
                self.assertGreater(
                    len(solve_solstice(puzzle.size, reduced, puzzle.anchors, limit=2)),
                    1,
                    f"Clue {pos} in seed {seed} was redundant",
                )

    def test_global_symmetry_without_anchor(self) -> None:
        """Without an S/M anchor, match clues are strictly invariant under S <-> M inversion."""
        puzzle = generate_minimal_puzzle(size=6, seed=101, target_max_clues=18)
        sols_no_anchor = solve_solstice(puzzle.size, puzzle.clues, {}, limit=4)
        self.assertEqual(len(sols_no_anchor), 2)
        a, b = sols_no_anchor
        for r in range(puzzle.size):
            for c in range(puzzle.size):
                self.assertNotEqual(a[r][c], b[r][c])

    def test_impossible_clue_returns_zero_solutions(self) -> None:
        # A corner cell only has 2 orthogonal neighbors, so a clue of 3 is impossible
        sols = solve_solstice(6, {(0, 0): 3}, {(0, 0): "S"}, limit=2)
        self.assertEqual(sols, [])


if __name__ == "__main__":
    unittest.main()
