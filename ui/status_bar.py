"""
Top 60px status bar component.
Displays game turn, key press feedback, AI evaluation/recommendation,
and acts as the draggable handle to move the window.
"""
import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional
import os
from PIL import Image, ImageTk
import config


class StatusBar(tk.Frame):
    def __init__(self, parent, on_drag_start: Callable, on_drag_motion: Callable):
        super().__init__(parent, height=config.STATUS_BAR_HEIGHT, bg=config.COLOR_STATUS_BG)
        self.pack_propagate(False)

        self.on_drag_start = on_drag_start
        self.on_drag_motion = on_drag_motion
        self.logo_img = None

        # String variables for dynamic updates
        self.var_turn = tk.StringVar(value="当前回合: 白棋 (我方/底部)")
        self.var_mode = tk.StringVar(value="[对局模式]")
        self.var_ai_move = tk.StringVar(value="AI推荐: 计算中...")
        self.var_eval = tk.StringVar(value="评分: 0.00")
        self.var_key_log = tk.StringVar(value="快捷键: ESC退出 | R重置 | M沙盒 | T切回合 | F翻转 | ←撤销 | →AI代走")

        self._build_ui()
        self._bind_drag_events()

    def _build_ui(self) -> None:
        """Create structured status bar layout."""
        # Top row: Turn info, mode badge, and AI evaluation
        top_row = tk.Frame(self, bg=config.COLOR_STATUS_BG)
        top_row.pack(fill=tk.X, padx=10, pady=(4, 2))

        # Mini App Logo Icon
        if os.path.exists(config.LOGO_PNG_PATH):
            try:
                pil_img = Image.open(config.LOGO_PNG_PATH)
                pil_img = pil_img.resize((22, 22), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(pil_img)
                self.lbl_logo = tk.Label(top_row, image=self.logo_img, bg=config.COLOR_STATUS_BG)
                self.lbl_logo.pack(side=tk.LEFT, padx=(0, 6))
            except Exception as e:
                print(f"[StatusBar] Logo load error: {e}")

        # Turn indicator
        self.lbl_turn = tk.Label(
            top_row,
            textvariable=self.var_turn,
            font=("Segoe UI", 10, "bold"),
            fg=config.COLOR_STATUS_TEXT,
            bg=config.COLOR_STATUS_BG
        )
        self.lbl_turn.pack(side=tk.LEFT)

        # Mode indicator (Sandbox / Normal)
        self.lbl_mode = tk.Label(
            top_row,
            textvariable=self.var_mode,
            font=("Segoe UI", 9, "bold"),
            fg=config.COLOR_STATUS_ACCENT,
            bg=config.COLOR_STATUS_BG
        )
        self.lbl_mode.pack(side=tk.LEFT, padx=(10, 0))

        # AI Recommendation & Eval (Right side)
        self.lbl_eval = tk.Label(
            top_row,
            textvariable=self.var_eval,
            font=("Segoe UI", 9, "bold"),
            fg=config.COLOR_STATUS_WARNING,
            bg=config.COLOR_STATUS_BG
        )
        self.lbl_eval.pack(side=tk.RIGHT, padx=(6, 0))

        self.lbl_ai_move = tk.Label(
            top_row,
            textvariable=self.var_ai_move,
            font=("Segoe UI", 10, "bold"),
            fg=config.COLOR_STATUS_SUCCESS,
            bg=config.COLOR_STATUS_BG
        )
        self.lbl_ai_move.pack(side=tk.RIGHT, padx=(0, 6))

        # Bottom row: Key hints / latest pressed key action feedback
        bottom_row = tk.Frame(self, bg=config.COLOR_STATUS_BG)
        bottom_row.pack(fill=tk.X, padx=10, pady=(0, 4))

        self.lbl_key_log = tk.Label(
            bottom_row,
            textvariable=self.var_key_log,
            font=("Segoe UI", 8),
            fg=config.COLOR_STATUS_MUTED,
            bg=config.COLOR_STATUS_BG
        )
        self.lbl_key_log.pack(side=tk.LEFT)

    def _bind_drag_events(self) -> None:
        """Bind mouse drag events on all child widgets to drag the main window."""
        widgets = [self, self.lbl_turn, self.lbl_mode, self.lbl_ai_move, self.lbl_eval, self.lbl_key_log]
        if hasattr(self, 'lbl_logo'):
            widgets.append(self.lbl_logo)
        for w in widgets:
            w.bind("<Button-1>", self.on_drag_start)
            w.bind("<B1-Motion>", self.on_drag_motion)

    def update_turn(self, turn_name: str, is_bottom_turn: bool) -> None:
        """Update current turn display."""
        color_prefix = "♙ " if "白棋" in turn_name else "♟ "
        self.var_turn.set(f"{color_prefix}回合: {turn_name}")
        if is_bottom_turn:
            self.lbl_turn.config(fg=config.COLOR_STATUS_TEXT)
        else:
            self.lbl_turn.config(fg=config.COLOR_STATUS_MUTED)

    def update_mode(self, is_sandbox: bool) -> None:
        """Update sandbox/normal mode badge."""
        if is_sandbox:
            self.var_mode.set("[自由沙盒编辑]")
            self.lbl_mode.config(fg=config.COLOR_STATUS_WARNING)
        else:
            self.var_mode.set("[对局模式]")
            self.lbl_mode.config(fg=config.COLOR_STATUS_ACCENT)

    def update_ai_analysis(self, best_move: Optional[str], eval_str: str, is_bottom_turn: bool) -> None:
        """Update AI recommendation and evaluation text."""
        self.var_eval.set(f"评分: {eval_str}")
        if not is_bottom_turn:
            self.var_ai_move.set("AI: 等待对手落子...")
            self.lbl_ai_move.config(fg=config.COLOR_STATUS_MUTED)
        elif best_move:
            if len(best_move) >= 4:
                move_display = f"{best_move[:2]} -> {best_move[2:4]}"
            else:
                move_display = best_move
            self.var_ai_move.set(f"AI推荐: {move_display}")
            self.lbl_ai_move.config(fg=config.COLOR_STATUS_SUCCESS)
        else:
            self.var_ai_move.set("AI: 思考中...")
            self.lbl_ai_move.config(fg=config.COLOR_STATUS_MUTED)

    def show_key_action(self, key_name: str, action_desc: str) -> None:
        """Flash latest pressed hotkey and action description."""
        self.var_key_log.set(f"最新操作: [{key_name}] {action_desc}  |  ESC:退出 R:重置 M:沙盒 T:切回合 F:翻转 ←:撤销 →:AI代走")
        self.lbl_key_log.config(fg=config.COLOR_STATUS_ACCENT)
        # Reset color after 2 seconds
        self.after(2000, lambda: self.lbl_key_log.config(fg=config.COLOR_STATUS_MUTED))
