"""
Chessboard Canvas component.
Renders transparent/semi-transparent board background, solid black grid lines,
properly scaled Unicode chess pieces (not bolded, padded within cells),
interactive drag-and-drop piece movement, and AI recommendation overlays.
"""
import math
import tkinter as tk
from typing import Callable, Optional, Tuple, Dict
import config
from core.board_state import BoardState


class BoardCanvas(tk.Canvas):
    def __init__(self, parent, board_state: BoardState, on_move_callback: Callable[[Tuple[int, int], Tuple[int, int]], None]):
        super().__init__(
            parent,
            bg=config.COLOR_BOARD_BG,
            highlightthickness=0,
            bd=0
        )
        self.board_state = board_state
        self.on_move_callback = on_move_callback

        # Visual state
        self.flipped: bool = False
        self.selected_square: Optional[Tuple[int, int]] = None
        self.dragged_piece: Optional[str] = None
        self.drag_start_sq: Optional[Tuple[int, int]] = None
        self.drag_current_pos: Optional[Tuple[int, int]] = None

        # AI Recommendation overlay
        self.ai_from_sq: Optional[str] = None
        self.ai_to_sq: Optional[str] = None

        # Bindings
        self.bind("<Configure>", self._on_resize)
        self.bind("<Button-1>", self._on_mouse_down)
        self.bind("<B1-Motion>", self._on_mouse_drag)
        self.bind("<ButtonRelease-1>", self._on_mouse_up)
        self.bind("<Button-3>", self._on_right_click)  # Right click to remove piece in sandbox

    @property
    def square_size(self) -> float:
        """Calculate current square size based on canvas dimensions."""
        w = max(self.winfo_width(), 100)
        h = max(self.winfo_height(), 100)
        return min(w, h) / 8.0

    def _on_resize(self, event) -> None:
        """Redraw board when canvas size changes."""
        self.redraw()

    def set_ai_recommendation(self, from_sq: Optional[str], to_sq: Optional[str]) -> None:
        """Update AI recommended move overlay."""
        self.ai_from_sq = from_sq
        self.ai_to_sq = to_sq
        self.redraw()

    def clear_ai_recommendation(self) -> None:
        """Clear AI recommendation overlay."""
        self.ai_from_sq = None
        self.ai_to_sq = None
        self.redraw()

    def toggle_flip(self) -> bool:
        """Toggle board flip (Black on bottom vs White on bottom)."""
        self.flipped = not self.flipped
        self.redraw()
        return self.flipped

    def get_square_from_pixel(self, px: int, py: int) -> Optional[Tuple[int, int]]:
        """Convert canvas pixel coordinate to (file, rank) indices 0-7."""
        sq_size = self.square_size
        if sq_size <= 0:
            return None

        file_idx = int(px // sq_size)
        grid_row = int(py // sq_size)

        if not (0 <= file_idx <= 7 and 0 <= grid_row <= 7):
            return None

        if not self.flipped:
            rank_idx = 7 - grid_row
        else:
            file_idx = 7 - file_idx
            rank_idx = grid_row

        return file_idx, rank_idx

    def get_pixel_from_square(self, file_idx: int, rank_idx: int) -> Tuple[float, float, float, float]:
        """Convert (file, rank) to square bounding box (x1, y1, x2, y2)."""
        sq_size = self.square_size
        if not self.flipped:
            col = file_idx
            row = 7 - rank_idx
        else:
            col = 7 - file_idx
            row = rank_idx

        x1 = col * sq_size
        y1 = row * sq_size
        x2 = x1 + sq_size
        y2 = y1 + sq_size
        return x1, y1, x2, y2

    def redraw(self) -> None:
        """Full redraw of the board grid, highlights, pieces, and overlays."""
        self.delete("all")

        sq_size = self.square_size
        if sq_size <= 0:
            return

        # 1. Draw subtle checkered squares & solid pure black grid lines
        for r in range(8):
            for f in range(8):
                x1, y1, x2, y2 = self.get_pixel_from_square(f, r)
                is_light = (f + r) % 2 != 0

                # Subtle square fill
                fill_color = "#111115" if not is_light else "#222228"
                self.create_rectangle(
                    x1, y1, x2, y2,
                    fill=fill_color,
                    outline="",
                    tags="board_bg"
                )

        # 2. Draw solid black grid lines (sharp 2px pure black)
        for i in range(9):
            pos = i * sq_size
            # Vertical line
            self.create_line(pos, 0, pos, 8 * sq_size, fill=config.COLOR_BOARD_LINE, width=2)
            # Horizontal line
            self.create_line(0, pos, 8 * sq_size, pos, fill=config.COLOR_BOARD_LINE, width=2)

        # 3. Draw rank & file labels (subtle on borders)
        font_label = ("Segoe UI", max(7, int(sq_size * 0.16)))
        for i in range(8):
            # File label (a-h)
            f_char = chr(ord('a') + (i if not self.flipped else 7 - i))
            x_f = i * sq_size + 4
            y_f = 8 * sq_size - 10
            self.create_text(x_f, y_f, text=f_char, font=font_label, fill="#71717a", anchor="nw")

            # Rank label (1-8)
            r_char = str(8 - i if not self.flipped else i + 1)
            x_r = 8 * sq_size - 10
            y_r = i * sq_size + 3
            self.create_text(x_r, y_r, text=r_char, font=font_label, fill="#71717a", anchor="ne")

        # 4. Draw AI recommended move highlight & arrow
        if self.ai_from_sq and self.ai_to_sq:
            self._draw_ai_move(self.ai_from_sq, self.ai_to_sq)

        # 5. Draw Selected square highlight
        if self.selected_square and self.selected_square != self.drag_start_sq:
            x1, y1, x2, y2 = self.get_pixel_from_square(*self.selected_square)
            self.create_rectangle(x1 + 2, y1 + 2, x2 - 2, y2 - 2, outline=config.COLOR_SELECTED, width=3)

        # 6. Draw Pieces
        # Piece size: ~48% of cell size for optimal neat look and clean padding
        piece_font_size = max(12, int(sq_size * 0.48))
        font_piece = ("Segoe UI Symbol", piece_font_size, "normal")

        for (f, r), piece_sym in self.board_state.grid.items():
            if not piece_sym:
                continue

            # If this piece is currently being dragged, don't draw it on the square
            if self.drag_start_sq == (f, r) and self.dragged_piece:
                continue

            x1, y1, x2, y2 = self.get_pixel_from_square(f, r)
            cx = (x1 + x2) / 2.0
            cy = (y1 + y2) / 2.0

            unicode_char = config.UNICODE_PIECES.get(piece_sym, piece_sym)
            is_white = piece_sym.isupper()
            piece_color = config.COLOR_WHITE_PIECE if is_white else config.COLOR_BLACK_PIECE

            # Draw subtle outline shadow for maximum contrast over any web board background
            shadow_color = "#000000" if is_white else "#ffffff"
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                self.create_text(
                    cx + dx, cy + dy,
                    text=unicode_char,
                    font=font_piece,
                    fill=shadow_color,
                    anchor="center"
                )

            # Draw piece character
            self.create_text(
                cx, cy,
                text=unicode_char,
                font=font_piece,
                fill=piece_color,
                anchor="center"
            )

        # 7. Draw dragged piece following cursor
        if self.dragged_piece and self.drag_current_pos:
            cx, cy = self.drag_current_pos
            unicode_char = config.UNICODE_PIECES.get(self.dragged_piece, self.dragged_piece)
            is_white = self.dragged_piece.isupper()
            piece_color = config.COLOR_WHITE_PIECE if is_white else config.COLOR_BLACK_PIECE
            shadow_color = "#000000" if is_white else "#ffffff"

            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                self.create_text(
                    cx + dx, cy + dy,
                    text=unicode_char,
                    font=font_piece,
                    fill=shadow_color,
                    anchor="center"
                )
            self.create_text(
                cx, cy,
                text=unicode_char,
                font=font_piece,
                fill=piece_color,
                anchor="center"
            )

    def _draw_ai_move(self, from_sq_str: str, to_sq_str: str) -> None:
        """Draw highlight squares and a stylish arrow for AI recommendation."""
        from_coords = BoardState.algebraic_to_coords(from_sq_str)
        to_coords = BoardState.algebraic_to_coords(to_sq_str)
        if not from_coords or not to_coords:
            return

        # Highlight source square
        x1, y1, x2, y2 = self.get_pixel_from_square(*from_coords)
        self.create_rectangle(x1 + 3, y1 + 3, x2 - 3, y2 - 3, outline=config.COLOR_HIGHLIGHT_FROM, width=3)

        # Highlight target square
        tx1, ty1, tx2, ty2 = self.get_pixel_from_square(*to_coords)
        self.create_rectangle(tx1 + 3, ty1 + 3, tx2 - 3, ty2 - 3, outline=config.COLOR_HIGHLIGHT_TO, width=3)

        # Directional Arrow from center to center
        cx1 = (x1 + x2) / 2.0
        cy1 = (y1 + y2) / 2.0
        cx2 = (tx1 + tx2) / 2.0
        cy2 = (ty1 + ty2) / 2.0

        # Shorten arrow slightly to avoid hitting square boundaries
        dx = cx2 - cx1
        dy = cy2 - cy1
        dist = math.hypot(dx, dy)
        if dist > 0:
            scale_end = max(0.0, (dist - 12) / dist)
            ax2 = cx1 + dx * scale_end
            ay2 = cy1 + dy * scale_end
            self.create_line(
                cx1, cy1, ax2, ay2,
                arrow=tk.LAST,
                arrowshape=(16, 20, 6),
                fill=config.COLOR_ARROW,
                width=4,
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND
            )

    # --- Mouse Event Handlers for Drag & Drop and Click-to-Move ---

    def _on_mouse_down(self, event) -> None:
        sq = self.get_square_from_pixel(event.x, event.y)
        if not sq:
            self.selected_square = None
            self.dragged_piece = None
            self.drag_start_sq = None
            self.redraw()
            return

        target_piece = self.board_state.get_piece(*sq)

        # Case 1: We ALREADY have a selected square (Click-to-Move / Click-to-Capture)
        if self.selected_square is not None:
            from_sq = self.selected_square
            from_piece = self.board_state.get_piece(*from_sq)

            # If user clicked the exact same square -> deselect
            if sq == from_sq:
                self.selected_square = None
                self.dragged_piece = None
                self.drag_start_sq = None
                self.redraw()
                return

            # Check piece colors
            is_same_color = False
            if from_piece and target_piece:
                is_same_color = (from_piece.isupper() == target_piece.isupper())

            if is_same_color and not self.board_state.sandbox_mode:
                # In normal mode, clicking another friendly piece switches selection to it
                self.selected_square = sq
                self.drag_start_sq = sq
                self.dragged_piece = target_piece
                self.drag_start_pos = (event.x, event.y)
                self.drag_current_pos = (event.x, event.y)
                self.drag_moved = False
                self.redraw()
                return
            else:
                # CAPTURE target piece (enemy piece, or any piece in sandbox, or empty square)
                self.selected_square = None
                self.dragged_piece = None
                self.drag_start_sq = None
                self.on_move_callback(from_sq, sq)
                return

        # Case 2: No square was previously selected -> Start selecting / dragging
        if target_piece:
            self.selected_square = sq
            self.drag_start_sq = sq
            self.dragged_piece = target_piece
            self.drag_start_pos = (event.x, event.y)
            self.drag_current_pos = (event.x, event.y)
            self.drag_moved = False
            self.redraw()
        else:
            self.selected_square = None
            self.redraw()

    def _on_mouse_drag(self, event) -> None:
        if self.dragged_piece and hasattr(self, 'drag_start_pos') and self.drag_start_pos:
            dx = event.x - self.drag_start_pos[0]
            dy = event.y - self.drag_start_pos[1]
            if dx * dx + dy * dy > 16:  # Moved more than 4 pixels
                self.drag_moved = True
            self.drag_current_pos = (event.x, event.y)
            self.redraw()

    def _on_mouse_up(self, event) -> None:
        if self.dragged_piece and self.drag_start_sq:
            dest_sq = self.get_square_from_pixel(event.x, event.y)
            from_sq = self.drag_start_sq

            # If user actually dragged across the board to a different square
            if hasattr(self, 'drag_moved') and self.drag_moved and dest_sq and dest_sq != from_sq:
                self.dragged_piece = None
                self.drag_start_sq = None
                self.drag_current_pos = None
                self.drag_moved = False
                self.selected_square = None
                # Unconditional capture / move to destination
                self.on_move_callback(from_sq, dest_sq)
                return

            # If it was just a click in-place (not a drag):
            self.dragged_piece = None
            self.drag_start_sq = None
            self.drag_current_pos = None
            self.drag_moved = False
            self.redraw()

    def _on_right_click(self, event) -> None:
        """In sandbox mode, right click deletes the piece on that square."""
        if not self.board_state.sandbox_mode:
            return
        sq = self.get_square_from_pixel(event.x, event.y)
        if sq:
            self.board_state.set_piece(sq[0], sq[1], None)
            self.selected_square = None
            self.redraw()
