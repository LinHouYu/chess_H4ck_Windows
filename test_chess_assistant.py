"""
Unit and integration tests for Chess Assistant modules.
"""
import os
import sys
import unittest
import chess

from config import STOCKFISH_PATH
from core.board_state import BoardState
from core.engine import (
    EngineWorker,
    analysis_limit,
    move_eval_limit,
    strength_options,
)
from core.mouse_controller import MouseController


class TestBoardState(unittest.TestCase):
    def setUp(self):
        self.bs = BoardState(bottom_color=chess.WHITE)

    def test_initial_board(self):
        self.assertEqual(self.bs.turn, chess.WHITE)
        self.assertEqual(self.bs.get_piece(4, 0), 'K')  # e1 King
        self.assertEqual(self.bs.get_piece(4, 7), 'k')  # e8 King
        self.assertTrue(self.bs.is_bottom_turn())

    def test_standard_move(self):
        # Move e2 -> e4: (4, 1) -> (4, 3)
        self.assertTrue(self.bs.move_piece((4, 1), (4, 3), auto_switch_turn=True))
        self.assertIsNone(self.bs.get_piece(4, 1))
        self.assertEqual(self.bs.get_piece(4, 3), 'P')
        self.assertEqual(self.bs.turn, chess.BLACK)
        self.assertFalse(self.bs.is_bottom_turn())

    def test_undo(self):
        # Move e2 -> e4
        self.bs.move_piece((4, 1), (4, 3))
        self.assertEqual(self.bs.turn, chess.BLACK)
        # Undo
        self.assertTrue(self.bs.undo())
        self.assertEqual(self.bs.turn, chess.WHITE)
        self.assertEqual(self.bs.get_piece(4, 1), 'P')
        self.assertIsNone(self.bs.get_piece(4, 3))

    def test_fen_tracks_undo_reset_and_turn_toggle(self):
        """The engine must never analyze a stale position after these actions."""
        start_fen = self.bs.get_fen()
        self.bs.move_piece((4, 1), (4, 3))
        self.assertNotEqual(self.bs.get_fen(), start_fen)

        self.bs.undo()
        self.assertEqual(self.bs.get_fen(), start_fen)

        self.bs.toggle_turn()
        self.assertIn(" b ", self.bs.get_fen())
        self.bs.toggle_turn()
        self.assertIn(" w ", self.bs.get_fen())

        self.bs.move_piece((4, 1), (4, 3))
        self.bs.reset()
        self.assertEqual(self.bs.get_fen(), start_fen)

    def test_forced_toggle_turn(self):
        self.assertEqual(self.bs.turn, chess.WHITE)
        self.bs.toggle_turn()
        self.assertEqual(self.bs.turn, chess.BLACK)
        self.bs.toggle_turn()
        self.assertEqual(self.bs.turn, chess.WHITE)

    def test_set_turn_for_sandbox_switch(self):
        start_fen = self.bs.get_fen()
        self.bs.set_turn(chess.BLACK)
        self.assertEqual(self.bs.turn, chess.BLACK)
        self.assertIn(" b ", self.bs.get_fen())
        # Selecting the current side again must be a no-op.
        self.bs.set_turn(chess.BLACK)
        self.assertEqual(self.bs.turn, chess.BLACK)
        self.bs.set_turn(chess.WHITE)
        self.assertEqual(self.bs.turn, chess.WHITE)
        self.assertEqual(self.bs.get_fen(), start_fen)

    def test_sandbox_free_placement(self):
        # Move queen illegally to any random square in sandbox
        self.bs.toggle_sandbox()
        self.assertTrue(self.bs.sandbox_mode)
        self.bs.move_piece((3, 0), (0, 5))
        self.assertEqual(self.bs.get_piece(0, 5), 'Q')
        fen = self.bs.get_fen()
        self.assertIsInstance(fen, str)
        self.assertIn("Q", fen)

    def test_sandbox_blocks_friendly_capture(self):
        self.bs.toggle_sandbox()
        history_len = len(self.bs.history)
        # White rook a1 must not be allowed to capture its own knight b1.
        self.assertFalse(self.bs.move_piece((0, 0), (1, 0)))
        self.assertEqual(self.bs.get_piece(0, 0), 'R')
        self.assertEqual(self.bs.get_piece(1, 0), 'N')
        self.assertEqual(len(self.bs.history), history_len)

        # Capturing an enemy piece is still allowed in sandbox mode.
        self.assertTrue(self.bs.move_piece((0, 0), (0, 7)))
        self.assertEqual(self.bs.get_piece(0, 7), 'R')
        self.assertIsNone(self.bs.get_piece(0, 0))

    def test_move_piece_can_override_turn_from_mover_color(self):
        # Even if the turn was forced incorrectly, the caller can derive the
        # next side from the color of the piece that just moved.
        self.bs.set_turn(chess.BLACK)
        self.assertTrue(
            self.bs.move_piece((4, 1), (4, 3), next_turn=chess.BLACK)
        )
        self.assertEqual(self.bs.turn, chess.BLACK)
        self.assertTrue(
            self.bs.move_piece((4, 6), (4, 4), next_turn=chess.WHITE)
        )
        self.assertEqual(self.bs.turn, chess.WHITE)

    def test_toggle_bottom_color(self):
        self.assertEqual(self.bs.bottom_color, chess.WHITE)
        self.assertTrue(self.bs.is_bottom_turn())
        self.bs.toggle_bottom_color()
        self.assertEqual(self.bs.bottom_color, chess.BLACK)
        # Turn is still White, so now bottom turn is False (playing as Black)
        self.assertFalse(self.bs.is_bottom_turn())
        self.assertEqual(self.bs.get_turn_name(), "白棋 (对手)")

    def test_player_color_is_the_legacy_bottom_color_alias(self):
        # Board orientation is now independent (canvas.flipped); this property
        # represents which color the player controls, not where it is drawn.
        self.assertEqual(self.bs.player_color, chess.WHITE)
        self.bs.player_color = chess.BLACK
        self.assertEqual(self.bs.bottom_color, chess.BLACK)
        self.assertFalse(self.bs.is_player_turn())
        self.assertFalse(self.bs.is_bottom_turn())

    def test_algebraic_conversions(self):
        self.assertEqual(BoardState.coords_to_algebraic(4, 1), "e2")
        self.assertEqual(BoardState.coords_to_algebraic(0, 0), "a1")
        self.assertEqual(BoardState.coords_to_algebraic(7, 7), "h8")
        self.assertEqual(BoardState.algebraic_to_coords("e4"), (4, 3))
        self.assertEqual(BoardState.algebraic_to_coords("a1"), (0, 0))


class TestMouseController(unittest.TestCase):
    def test_coordinate_mapping(self):
        # Mock window geometry: win_x=100, win_y=100, win_w=800, win_h=860, status_h=60, board_h=800, flipped=False
        def mock_geometry():
            return 100, 100, 800, 860, 60, 800, False

        mc = MouseController(mock_geometry)
        # Square size = 800 / 8 = 100
        # a1 (file 0, rank 0 -> grid col 0, row 7):
        # center_x = 100 + (0 + 0.5)*100 = 150
        # center_y = 100 + 60 + (7 - 0 + 0.5)*100 = 160 + 750 = 910
        coords = mc.square_to_screen_coords("a1")
        self.assertEqual(coords, (150, 910))

        # e4 (file 4, rank 3 -> grid col 4, row 4):
        # center_x = 100 + (4 + 0.5)*100 = 550
        # center_y = 100 + 60 + (7 - 3 + 0.5)*100 = 160 + 450 = 610
        coords = mc.square_to_screen_coords("e4")
        self.assertEqual(coords, (550, 610))

    def test_flipped_coordinate_mapping(self):
        # Flipped geometry (Black on bottom)
        def mock_geometry_flipped():
            return 100, 100, 800, 860, 60, 800, True

        mc = MouseController(mock_geometry_flipped)
        # In flipped view:
        # a1 (file 0, rank 0) is at top right:
        # center_x = 100 + (7 - 0 + 0.5)*100 = 850
        # center_y = 100 + 60 + (0 + 0.5)*100 = 210
        coords_a1 = mc.square_to_screen_coords("a1")
        self.assertEqual(coords_a1, (850, 210))

        # e7 (file 4, rank 6) in flipped view:
        # center_x = 100 + (7 - 4 + 0.5)*100 = 450
        # center_y = 100 + 60 + (6 + 0.5)*100 = 810
        coords_e7 = mc.square_to_screen_coords("e7")
        self.assertEqual(coords_e7, (450, 810))


class TestEngineWorker(unittest.TestCase):
    def test_stockfish_analysis(self):
        if not os.path.exists(STOCKFISH_PATH):
            self.skipTest("Stockfish binary not found")

        results = []
        def on_result(best_move, eval_str, from_sq, to_sq):
            results.append((best_move, eval_str, from_sq, to_sq))

        worker = EngineWorker(callback=on_result)
        self.assertTrue(worker.start())

        # Test initial position analysis
        bs = BoardState()
        worker.request_analysis(bs.get_fen(), is_bottom_turn=True)

        import time
        for _ in range(20):
            if results:
                break
            time.sleep(0.1)

        worker.stop()
        self.assertTrue(len(results) > 0)
        best_move, eval_str, from_sq, to_sq = results[-1]
        self.assertIsNotNone(best_move)
        self.assertIsNotNone(from_sq)
        self.assertIsNotNone(to_sq)
        print(f"Engine test passed! Best move: {best_move}, Eval: {eval_str}")

    def test_move_scores_for_selected_piece(self):
        if not os.path.exists(STOCKFISH_PATH):
            self.skipTest("Stockfish binary not found")

        results = []
        worker = EngineWorker(move_score_callback=lambda *args: results.append(args))
        self.assertTrue(worker.start())

        bs = BoardState()
        moves = [
            move.uci()
            for move in bs.get_board_copy().legal_moves
            if move.from_square == chess.G1
        ]
        worker.request_move_scores(bs.get_fen(), "g1", moves, 77)

        import time
        for _ in range(100):
            if results:
                break
            time.sleep(0.05)

        worker.stop()
        self.assertTrue(results, "move-score callback was not called")
        request_id, fen, from_sq, scores, error = results[-1]
        self.assertEqual(request_id, 77)
        self.assertEqual(fen, bs.get_fen())
        self.assertEqual(from_sq, "g1")
        self.assertIsNone(error)
        self.assertEqual(set(scores.keys()), {chess.F3, chess.H3})
        for square, score in scores.items():
            self.assertEqual(score.to_square, square)
            self.assertTrue(score.cp is not None or score.mate is not None)
        print(
            "Move score test passed:",
            {chess.square_name(k): v.label for k, v in scores.items()},
        )

    def test_best_move_available_regardless_of_bottom_flag(self):
        """The UI gates hint visibility itself (sandbox switches / F flip)."""
        if not os.path.exists(STOCKFISH_PATH):
            self.skipTest("Stockfish binary not found")

        results = []
        worker = EngineWorker(callback=lambda *args: results.append(args))
        self.assertTrue(worker.start())
        bs = BoardState()
        # False used to mean "don't calculate a best move"; now the worker
        # always reports the side-to-move best move and the UI decides whether
        # to display it.
        worker.request_analysis(bs.get_fen(), False)

        import time
        for _ in range(100):
            if results:
                break
            time.sleep(0.05)

        worker.stop()
        self.assertTrue(results, "analysis callback was not called")
        best_move, _eval_str, from_sq, to_sq = results[-1]
        self.assertIsNotNone(best_move)
        self.assertIsNotNone(from_sq)
        self.assertIsNotNone(to_sq)


class TestEngineQueuePolicy(unittest.TestCase):
    @staticmethod
    def _tasks(worker):
        return list(worker._queue.queue)

    def test_score_request_keeps_pending_analysis(self):
        worker = EngineWorker()
        worker.request_analysis("fen-1", True)
        worker.request_move_scores("fen-1", "g1", ["g1f3"], 1)
        self.assertEqual([task[0] for task in self._tasks(worker)], ["analysis", "move_scores"])

        # A newer score request replaces the old one but keeps the analysis.
        worker.request_move_scores("fen-1", "g1", ["g1h3"], 2)
        tasks = self._tasks(worker)
        self.assertEqual([task[0] for task in tasks], ["analysis", "move_scores"])
        self.assertEqual(tasks[-1][-1], 2)

        worker.cancel_move_scores()
        self.assertEqual([task[0] for task in self._tasks(worker)], ["analysis"])

        # A new position makes any pending score request stale.
        worker.request_move_scores("fen-2", "g2", ["g2g3"], 3)
        worker.request_analysis("fen-2", False)
        tasks = self._tasks(worker)
        self.assertEqual([task[0] for task in tasks], ["analysis"])
        self.assertEqual(tasks[0][1], "fen-2")

    def test_strength_change_survives_analysis_refresh(self):
        worker = EngineWorker()
        worker.set_strength(True, 3500)
        worker.request_analysis("fen-1", True)
        self.assertEqual(
            [task[0] for task in self._tasks(worker)],
            ["set_strength", "analysis"],
        )

        # A second strength change must still be applied before the fresh
        # analysis, even though the older pending strength task is replaced.
        worker.set_strength(False, 2000)
        worker.request_analysis("fen-2", True)
        self.assertEqual(
            [task[0] for task in self._tasks(worker)],
            ["set_strength", "analysis"],
        )
        self.assertEqual(worker.ai_elo, 2000)
        self.assertFalse(worker.ai_unlimited)


class TestAIStrength(unittest.TestCase):
    def test_unlimited_disables_limit_strength(self):
        self.assertEqual(
            strength_options(True, 3500, 1320, 3190),
            {"UCI_LimitStrength": False},
        )

    def test_elo_is_clamped_to_engine_bounds(self):
        self.assertEqual(
            strength_options(False, 3500, 1320, 3190)["UCI_Elo"], 3190
        )
        self.assertEqual(
            strength_options(False, 500, 1320, 3190)["UCI_Elo"], 1320
        )

    def test_elo_in_range_is_preserved(self):
        self.assertEqual(
            strength_options(False, 2000, 1320, 3190)["UCI_Elo"], 2000
        )

    def test_defaults_match_requested_3500(self):
        from config import DEFAULT_AI_ELO, DEFAULT_AI_UNLIMITED

        self.assertEqual(DEFAULT_AI_ELO, 3500)
        self.assertFalse(DEFAULT_AI_UNLIMITED)

    def test_analysis_search_profiles_are_fixed(self):
        limited = analysis_limit(False)
        self.assertEqual((limited.depth, limited.time), (15, 0.5))
        unlimited = analysis_limit(True)
        self.assertEqual((unlimited.depth, unlimited.time), (30, 1.0))

    def test_move_score_search_profiles_have_time_cap(self):
        limited = move_eval_limit(False)
        self.assertEqual((limited.depth, limited.time), (12, 1.0))
        unlimited = move_eval_limit(True)
        self.assertEqual((unlimited.depth, unlimited.time), (16, 1.0))


if __name__ == "__main__":
    unittest.main()
