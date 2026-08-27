"""
Main Application Window for Chess Assistant.
Manages window lifecycle, frameless top-level overlay, dragging, resizing,
keyboard shortcut dispatch, and links UI with the core engine and mouse controller.
"""
import ctypes
import os
import sys
import tkinter as tk
from typing import Optional, Tuple
import chess

import config
from core.board_state import BoardState
from core.engine import EngineWorker
from core.mouse_controller import MouseController
from ui.status_bar import StatusBar
from ui.board_canvas import BoardCanvas


class ChessOverlayApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # Window geometry
        self.win_x = 300
        self.win_y = 150
        self.board_size = config.DEFAULT_BOARD_HEIGHT
        self.status_height = config.STATUS_BAR_HEIGHT
        self.win_width = self.board_size
        self.win_height = self.status_height + self.board_size

        # Frameless, top-most, translucent window
        self.overrideredirect(True)
        self.attributes('-topmost', True)
        self.attributes('-alpha', config.DEFAULT_WINDOW_ALPHA)
        self.geometry(f"{self.win_width}x{self.win_height}+{self.win_x}+{self.win_y}")
        self.configure(bg=config.COLOR_BOARD_BG)

        # Set App / Taskbar Icon
        if os.path.exists(config.LOGO_ICO_PATH):
            try:
                self.iconbitmap(config.LOGO_ICO_PATH)
            except Exception:
                pass
        elif os.path.exists(config.LOGO_PNG_PATH):
            try:
                from PIL import Image, ImageTk
                self._app_icon_photo = ImageTk.PhotoImage(Image.open(config.LOGO_PNG_PATH))
                self.iconphoto(False, self._app_icon_photo)
            except Exception:
                pass

        # Dragging state
        self._drag_start_x = 0
        self._drag_start_y = 0

        # Resizing state
        self._resize_start_x = 0
        self._resize_start_y = 0
        self._initial_board_size = self.board_size

        # Core logic instances
        self.board_state = BoardState(bottom_color=chess.WHITE)
        self.mouse_controller = MouseController(self._get_geometry_info)
        self.engine_worker = EngineWorker(callback=self._on_engine_result)

        # Build UI Components
        self.status_bar = StatusBar(self, on_drag_start=self._on_drag_start, on_drag_motion=self._on_drag_motion)
        self.status_bar.pack(side=tk.TOP, fill=tk.X)

        self.canvas = BoardCanvas(self, self.board_state, on_move_callback=self._on_user_move)
        self.canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Bottom Resize Grip Handle
        self._create_resize_grip()

        # Keyboard Bindings
        self._bind_shortcuts()

        # Start Stockfish Engine
        self.engine_worker.start()
        self._trigger_analysis()

    def _create_resize_grip(self) -> None:
        """Create a draggable resize grip at the bottom-right corner."""
        self.grip = tk.Label(
            self,
            text="◢",
            font=("Segoe UI", 10),
            fg=config.COLOR_STATUS_MUTED,
            bg=config.COLOR_BOARD_BG,
            cursor="size_nw_se"
        )
        self.grip.place(relx=1.0, rely=1.0, anchor="se", x=-2, y=-2)
        self.grip.bind("<Button-1>", self._on_resize_start)
        self.grip.bind("<B1-Motion>", self._on_resize_motion)

    def _get_geometry_info(self) -> Tuple[int, int, int, int, int, int, bool]:
        """Returns (win_x, win_y, win_w, win_h, status_h, board_h, flipped)."""
        return (
            self.win_x,
            self.win_y,
            self.win_width,
            self.win_height,
            self.status_height,
            self.board_size,
            self.canvas.flipped
        )

    # --- Window Dragging ---

    def _on_drag_start(self, event) -> None:
        self._drag_start_x = event.x_root - self.win_x
        self._drag_start_y = event.y_root - self.win_y

    def _on_drag_motion(self, event) -> None:
        self.win_x = event.x_root - self._drag_start_x
        self.win_y = event.y_root - self._drag_start_y
        self.geometry(f"{self.win_width}x{self.win_height}+{self.win_x}+{self.win_y}")

    # --- Window Resizing ---

    def _on_resize_start(self, event) -> None:
        self._resize_start_x = event.x_root
        self._resize_start_y = event.y_root
        self._initial_board_size = self.board_size

    def _on_resize_motion(self, event) -> None:
        delta_x = event.x_root - self._resize_start_x
        delta_y = event.y_root - self._resize_start_y
        delta = max(delta_x, delta_y)

        new_size = int(self._initial_board_size + delta)
        new_size = max(config.MIN_BOARD_SIZE, min(config.MAX_BOARD_SIZE, new_size))

        self.board_size = new_size
        self.win_width = new_size
        self.win_height = self.status_height + new_size
        self.geometry(f"{self.win_width}x{self.win_height}+{self.win_x}+{self.win_y}")
        self.canvas.redraw()

    # --- Keyboard Shortcuts ---

    def _bind_shortcuts(self) -> None:
        """Bind global keyboard shortcuts."""
        self.bind_all("<Escape>", self._on_key_esc)
        self.bind_all("<Key-r>", self._on_key_reset)
        self.bind_all("<Key-R>", self._on_key_reset)
        self.bind_all("<Key-m>", self._on_key_sandbox)
        self.bind_all("<Key-M>", self._on_key_sandbox)
        self.bind_all("<Key-t>", self._on_key_toggle_turn)
        self.bind_all("<Key-T>", self._on_key_toggle_turn)
        self.bind_all("<Key-f>", self._on_key_flip_board)
        self.bind_all("<Key-F>", self._on_key_flip_board)
        self.bind_all("<Left>", self._on_key_undo)
        self.bind_all("<Right>", self._on_key_ai_move)

    def _on_key_esc(self, event=None) -> None:
        """Exit application cleanly."""
        print("[App] Exiting application...")
        self.engine_worker.stop()
        self.destroy()
        sys.exit(0)

    def _on_key_reset(self, event=None) -> None:
        """Reset board to start position."""
        self.board_state.reset()
        self.canvas.clear_ai_recommendation()
        self.canvas.redraw()
        self.status_bar.update_turn(self.board_state.get_turn_name(), self.board_state.is_bottom_turn())
        self.status_bar.show_key_action("R", "已重置棋盘为开局状态")
        self._trigger_analysis()

    def _on_key_sandbox(self, event=None) -> None:
        """Toggle sandbox edit mode."""
        is_sandbox = self.board_state.toggle_sandbox()
        self.status_bar.update_mode(is_sandbox)
        mode_text = "开启自由沙盒编辑 (右键可删子)" if is_sandbox else "关闭沙盒，进入对局模式"
        self.status_bar.show_key_action("M", mode_text)
        self._trigger_analysis()

    def _on_key_toggle_turn(self, event=None) -> None:
        """Force toggle active turn (White <-> Black)."""
        self.board_state.toggle_turn()
        self.canvas.redraw()
        turn_name = self.board_state.get_turn_name()
        self.status_bar.update_turn(turn_name, self.board_state.is_bottom_turn())
        self.status_bar.show_key_action("T", f"强制切换回合为: {turn_name}")
        self._trigger_analysis()

    def _on_key_flip_board(self, event=None) -> None:
        """Flip board orientation (White on bottom <-> Black on bottom)."""
        is_flipped = self.canvas.toggle_flip()
        self.board_state.bottom_color = chess.BLACK if is_flipped else chess.WHITE
        turn_name = self.board_state.get_turn_name()
        self.status_bar.update_turn(turn_name, self.board_state.is_bottom_turn())
        flipped_text = "黑棋在下 (我方执黑)" if is_flipped else "白棋在下 (我方执白)"
        self.status_bar.show_key_action("F", f"已翻转棋盘: {flipped_text}")
        self._trigger_analysis()

    def _on_key_undo(self, event=None) -> None:
        """Undo last move / previous state."""
        if self.board_state.undo():
            self.canvas.clear_ai_recommendation()
            self.canvas.redraw()
            self.status_bar.update_turn(self.board_state.get_turn_name(), self.board_state.is_bottom_turn())
            self.status_bar.show_key_action("←", "已撤销上一步操作")
            self._trigger_analysis()
        else:
            self.status_bar.show_key_action("←", "无更多历史操作可撤销")

    def _on_key_ai_move(self, event=None) -> None:
        """Execute AI recommended move using mouse simulation on underlying window."""
        if not self.board_state.is_bottom_turn():
            self.status_bar.show_key_action("→", "当前非我方回合，无法代走")
            return

        from_sq = self.engine_worker.latest_from_sq
        to_sq = self.engine_worker.latest_to_sq

        if not from_sq or not to_sq:
            self.status_bar.show_key_action("→", "AI 仍在分析中，请稍候...")
            return

        self.status_bar.show_key_action("→", f"AI 正在执行底层走子: {from_sq} -> {to_sq}")

        hwnd = self.winfo_id()
        # Find root hwnd if needed
        try:
            parent_hwnd = ctypes.windll.user32.GetParent(hwnd)
            target_hwnd = parent_hwnd if parent_hwnd != 0 else hwnd
        except Exception:
            target_hwnd = hwnd

        self.mouse_controller.execute_move(
            hwnd=target_hwnd,
            from_sq=from_sq,
            to_sq=to_sq,
            on_complete_callback=self._on_ai_move_completed
        )

    def _on_ai_move_completed(self, from_sq: str, to_sq: str) -> None:
        """Callback when mouse automation finishes executing the move."""
        from_coords = BoardState.algebraic_to_coords(from_sq)
        to_coords = BoardState.algebraic_to_coords(to_sq)

        if from_coords and to_coords:
            # Update local board state
            self.after(0, lambda: self._apply_ai_move_to_state(from_coords, to_coords, from_sq, to_sq))

    def _apply_ai_move_to_state(self, from_coords, to_coords, from_sq, to_sq) -> None:
        self.board_state.move_piece(from_coords, to_coords, auto_switch_turn=True)
        self.canvas.clear_ai_recommendation()
        self.canvas.redraw()
        turn_name = self.board_state.get_turn_name()
        self.status_bar.update_turn(turn_name, self.board_state.is_bottom_turn())
        self.status_bar.show_key_action("→", f"AI 已落子: {from_sq} -> {to_sq}")
        self._trigger_analysis()

    # --- Board & Engine Coordination ---

    def _on_user_move(self, from_sq: Tuple[int, int], to_sq: Tuple[int, int]) -> None:
        """Triggered when player drags and drops any piece on the board."""
        from_alg = BoardState.coords_to_algebraic(*from_sq)
        to_alg = BoardState.coords_to_algebraic(*to_sq)

        self.board_state.move_piece(from_sq, to_sq, auto_switch_turn=True)
        self.canvas.redraw()
        turn_name = self.board_state.get_turn_name()
        self.status_bar.update_turn(turn_name, self.board_state.is_bottom_turn())
        self.status_bar.show_key_action("移动", f"{from_alg} -> {to_alg}")
        self._trigger_analysis()

    def _trigger_analysis(self) -> None:
        """Send current FEN to Stockfish background worker."""
        fen = self.board_state.get_fen()
        is_bottom = self.board_state.is_bottom_turn()
        self.engine_worker.request_analysis(fen, is_bottom)

    def _on_engine_result(self, best_move: Optional[str], eval_str: str, from_sq: Optional[str], to_sq: Optional[str]) -> None:
        """Callback from engine worker thread on analysis result."""
        # Dispatch to Tkinter main thread
        self.after(0, lambda: self._update_ui_with_analysis(best_move, eval_str, from_sq, to_sq))

    def _update_ui_with_analysis(self, best_move: Optional[str], eval_str: str, from_sq: Optional[str], to_sq: Optional[str]) -> None:
        is_bottom = self.board_state.is_bottom_turn()
        self.status_bar.update_ai_analysis(best_move, eval_str, is_bottom)
        if is_bottom and from_sq and to_sq:
            self.canvas.set_ai_recommendation(from_sq, to_sq)
        else:
            self.canvas.clear_ai_recommendation()
