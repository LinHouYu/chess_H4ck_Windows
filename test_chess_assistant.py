"""
Unit and integration tests for Chess Assistant modules.
"""
import os
import sys
import unittest
import chess

from config import STOCKFISH_PATH
from core.board_state import BoardState
from core.engine import EngineWorker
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

    def test_forced_toggle_turn(self):
        self.assertEqual(self.bs.turn, chess.WHITE)
        self.bs.toggle_turn()
        self.assertEqual(self.bs.turn, chess.BLACK)
        self.bs.toggle_turn()
        self.assertEqual(self.bs.turn, chess.WHITE)

    def test_sandbox_free_placement(self):
        # Move queen illegally to any random square in sandbox
        self.bs.toggle_sandbox()
        self.assertTrue(self.bs.sandbox_mode)
        self.bs.move_piece((3, 0), (0, 5))
        self.assertEqual(self.bs.get_piece(0, 5), 'Q')
        fen = self.bs.get_fen()
        self.assertIsInstance(fen, str)
        self.assertIn("Q", fen)

    def test_toggle_bottom_color(self):
        self.assertEqual(self.bs.bottom_color, chess.WHITE)
        self.assertTrue(self.bs.is_bottom_turn())
        self.bs.toggle_bottom_color()
        self.assertEqual(self.bs.bottom_color, chess.BLACK)
        # Turn is still White, so now bottom turn is False (playing as Black)
        self.assertFalse(self.bs.is_bottom_turn())
        self.assertEqual(self.bs.get_turn_name(), "白棋 (对手/顶部)")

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


if __name__ == "__main__":
    unittest.main()
