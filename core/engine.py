"""
Stockfish AI Engine worker module.
Runs in a background thread to prevent GUI freezes.
Provides real-time best move suggestions and position evaluations.
"""
import os
import sys
import subprocess
import queue
import threading
import time
from typing import Callable, Optional, Dict, Any
import config

# Prevent any background child processes (Stockfish) from opening CMD/console windows
if sys.platform == "win32":
    _orig_popen = subprocess.Popen
    def _hidden_popen(*args, **kwargs):
        if "creationflags" not in kwargs:
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        if "startupinfo" not in kwargs:
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow = subprocess.SW_HIDE
            kwargs["startupinfo"] = si
        return _orig_popen(*args, **kwargs)
    subprocess.Popen = _hidden_popen

from stockfish import Stockfish


class EngineWorker:
    def __init__(self, callback: Optional[Callable[[Optional[str], str, Optional[str], Optional[str]], None]] = None):
        """
        :param callback: Function called on UI thread with (best_move, eval_str, from_sq, to_sq)
        """
        self.callback = callback
        self._queue = queue.Queue()
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._stockfish: Optional[Stockfish] = None
        self._lock = threading.Lock()
        self.latest_best_move: Optional[str] = None
        self.latest_from_sq: Optional[str] = None
        self.latest_to_sq: Optional[str] = None
        self.latest_eval_str: str = "就绪"

    def start(self) -> bool:
        """Start the background analysis worker thread."""
        if self._running:
            return True

        if not os.path.exists(config.STOCKFISH_PATH):
            print(f"[Engine] Error: Stockfish not found at {config.STOCKFISH_PATH}")
            return False

        try:
            self._stockfish = Stockfish(
                path=config.STOCKFISH_PATH,
                depth=config.ENGINE_DEFAULT_DEPTH,
                parameters={
                    "Threads": config.ENGINE_THREADS,
                    "Hash": 64,
                    "Minimum Thinking Time": 50
                }
            )
            self._running = True
            self._thread = threading.Thread(target=self._worker_loop, daemon=True)
            self._thread.start()
            print("[Engine] Stockfish engine successfully initialized and running.")
            return True
        except Exception as e:
            print(f"[Engine] Exception initializing Stockfish: {e}")
            return False

    def stop(self) -> None:
        """Stop worker and release engine resources."""
        self._running = False
        self._queue.put(None)
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)
        if self._stockfish:
            try:
                self._stockfish.send_quit_command()
            except Exception:
                pass
            self._stockfish = None

    def request_analysis(self, fen: str, is_bottom_turn: bool) -> None:
        """
        Queue a new position for analysis.
        Clears pending outdated requests to keep analysis real-time.
        """
        # Drain older queued tasks
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break
        self._queue.put((fen, is_bottom_turn))

    def _worker_loop(self) -> None:
        """Background worker thread loop."""
        while self._running:
            try:
                item = self._queue.get(timeout=0.2)
                if item is None or not self._running:
                    break

                fen, is_bottom_turn = item
                self._perform_analysis(fen, is_bottom_turn)
            except queue.Empty:
                continue
            except Exception as e:
                print(f"[Engine Worker] Error in loop: {e}")

    def _init_stockfish(self) -> bool:
        """Helper to create or re-create Stockfish instance."""
        try:
            if self._stockfish:
                try:
                    self._stockfish.send_quit_command()
                except Exception:
                    pass
                self._stockfish = None
            self._stockfish = Stockfish(
                path=config.STOCKFISH_PATH,
                depth=config.ENGINE_DEFAULT_DEPTH,
                parameters={
                    "Threads": config.ENGINE_THREADS,
                    "Hash": 64,
                    "Minimum Thinking Time": 50
                }
            )
            return True
        except Exception as e:
            print(f"[Engine] Error initializing Stockfish: {e}")
            return False

    def _perform_analysis(self, fen: str, is_bottom_turn: bool) -> None:
        """Analyze position using Stockfish with full crash tolerance and recovery."""
        if not self._stockfish:
            if not self._init_stockfish():
                return

        best_move = None
        eval_str = "自定义局面"
        from_sq = None
        to_sq = None

        try:
            with self._lock:
                try:
                    # Check if fen is valid for Stockfish
                    self._stockfish.set_fen_position(fen)
                    evaluation = self._stockfish.get_evaluation()
                    eval_type = evaluation.get("type", "cp")
                    eval_val = evaluation.get("value", 0)

                    if eval_type == "mate":
                        eval_str = f"杀棋 #{eval_val}"
                    else:
                        score = eval_val / 100.0
                        eval_str = f"{score:+.2f}"

                    if is_bottom_turn:
                        best_move = self._stockfish.get_best_move_time(config.ENGINE_TIME_LIMIT_MS)
                    else:
                        best_move = None

                    if best_move and len(best_move) >= 4:
                        from_sq = best_move[:2]
                        to_sq = best_move[2:4]
                except Exception as ex:
                    # FEN might be non-standard / custom sandbox
                    eval_str = "自定义局面"
                    best_move = None
                    from_sq = None
                    to_sq = None
                    # Auto recover engine instance in case of crash
                    self._init_stockfish()

            self.latest_best_move = best_move
            self.latest_from_sq = from_sq
            self.latest_to_sq = to_sq
            self.latest_eval_str = eval_str

            if self.callback:
                self.callback(best_move, eval_str, from_sq, to_sq)

        except Exception as e:
            print(f"[Engine] Analysis error: {e}")
            self._init_stockfish()
