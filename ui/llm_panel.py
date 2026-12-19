"""Floating AI commentary panel (OpenAI-compatible LLM)."""
from __future__ import annotations

import queue
import threading
import tkinter as tk
from typing import Any, Callable, Dict, List, Optional

import config
from core.llm_assist import (
    LLMError,
    build_position_messages,
    build_summary_messages,
    chat_completion,
)
from ui.markdown_render import configure_markdown_tags, render_markdown


BG = config.COLOR_STATUS_BG
FG = config.COLOR_STATUS_TEXT
MUTED = config.COLOR_STATUS_MUTED
ACCENT = config.COLOR_STATUS_ACCENT
WARNING = config.COLOR_STATUS_WARNING
EDIT_BG = "#27272a"
BORDER = "#3f3f46"

PLACEHOLDER_TEXT = """## 暂无 AI 输出

- 填写并修改 API 配置后，自动点评会在新的 Stockfish 分析到达时生成一页点评。
- 也可点「分析当前局面」手动请求；对局结束后点「总结全局棋谱」做完整复盘。
- 每次 AI 输出占用一页，用下方「◀ 上页」「下页 ▶」翻页；「清空」会删除所有页。
- AI 回复中的 Markdown（标题、粗体、列表、表格、代码块等）会自动渲染。
- 勾选「关闭思考」后，请求体会附加 `reasoning_effort: "none"`（需要服务端支持）。
- API Key 只保存在本次运行内存中。
"""


class LLMPanel(tk.Toplevel):
    """A side panel that talks to an OpenAI-compatible chat API."""

    PANEL_WIDTH = 430

    def __init__(
        self,
        parent,
        context_provider: Callable[[], Dict[str, Any]],
        on_visibility_change: Optional[Callable[[bool], None]] = None,
    ):
        super().__init__(parent)
        self.parent = parent
        self.context_provider = context_provider
        self.on_visibility_change = on_visibility_change
        self.title("Chess Assistant — AI 棋局点评")
        self.configure(bg=BG)
        try:
            self.attributes("-topmost", True)
            self.attributes("-alpha", 1.0)
        except tk.TclError:
            pass
        if hasattr(parent, "iconbitmap"):
            try:
                icon = config.LOGO_ICO_PATH
                if icon:
                    self.iconbitmap(icon)
            except Exception:
                pass
        self.protocol("WM_DELETE_WINDOW", self.hide)
        self.bind("<Escape>", self._on_escape)
        self._visible = False
        self._panel_height = 684
        self._queue: "queue.Queue[tuple]" = queue.Queue()
        self._request_seq = 0
        self._busy = False
        self._current_request_id: Optional[int] = None
        self._pending_auto = False
        self._last_auto_signature: Optional[tuple] = None
        self._config_touched = False

        # Each successful (or failed) AI output is one page.
        self.pages: List[Dict[str, Any]] = []
        self._page_index = -1

        self.var_base_url = tk.StringVar(value="https://api.openai.com/v1")
        self.var_api_key = tk.StringVar(value="")
        self.var_model = tk.StringVar(value="gpt-4o-mini")
        self.var_proxy = tk.StringVar(value="")
        self.var_auto = tk.BooleanVar(value=True)
        self.var_disable_thinking = tk.BooleanVar(value=False)
        self.var_status = tk.StringVar(value="就绪：请先填写并核对 API 配置")
        self.var_page_info = tk.StringVar(value="0 / 0")

        self._build_ui()
        for var in (self.var_base_url, self.var_api_key, self.var_model, self.var_proxy):
            var.trace_add("write", self._on_config_changed)
        self.withdraw()
        self._poll_results()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        header = tk.Frame(self, bg=BG)
        header.pack(fill=tk.X, padx=12, pady=(10, 4))
        tk.Label(
            header,
            text="AI 棋局点评",
            font=("Segoe UI", 12, "bold"),
            fg=FG,
            bg=BG,
        ).pack(side=tk.LEFT)
        tk.Button(
            header,
            text="收起",
            command=self.hide,
            font=("Segoe UI", 8),
            fg=FG,
            bg="#3f3f46",
            activebackground="#52525b",
            activeforeground=FG,
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=8,
            pady=1,
            cursor="hand2",
            takefocus=0,
        ).pack(side=tk.RIGHT)

        tk.Label(
            self,
            text="OpenAI 兼容 API · 悬浮窗默认关闭 · 配置仅保存在本次运行",
            font=("Segoe UI", 8),
            fg=MUTED,
            bg=BG,
        ).pack(fill=tk.X, padx=12, pady=(0, 6))

        cfg = tk.Frame(self, bg=BG)
        cfg.pack(fill=tk.X, padx=12, pady=(0, 6))
        cfg.columnconfigure(1, weight=1)
        self._add_field(cfg, 0, "Base URL", self.var_base_url, show=None)
        self._add_field(cfg, 1, "API Key", self.var_api_key, show="*")
        self._add_field(cfg, 2, "Model", self.var_model, show=None)
        self._add_field(cfg, 3, "代理(可选)", self.var_proxy, show=None)

        actions = tk.Frame(self, bg=BG)
        actions.pack(fill=tk.X, padx=12, pady=(0, 4))
        self.chk_auto = self._make_check(
            actions, "自动点评", self.var_auto, self._on_auto_toggle
        )
        self.chk_auto.pack(side=tk.LEFT, padx=(0, 3))
        self.chk_disable_thinking = self._make_check(
            actions, "关闭思考", self.var_disable_thinking, None
        )
        self.chk_disable_thinking.pack(side=tk.LEFT, padx=(0, 3))
        self.btn_analyze = self._make_button(
            actions, "分析当前局面", self._on_manual_analyze
        )
        self.btn_analyze.pack(side=tk.LEFT, padx=(0, 2))
        self.btn_summary = self._make_button(
            actions, "总结全局棋谱", self._on_summary
        )
        self.btn_summary.pack(side=tk.LEFT)

        self.lbl_status = tk.Label(
            self,
            textvariable=self.var_status,
            font=("Segoe UI", 8),
            fg=ACCENT,
            bg=BG,
            anchor="w",
        )
        self.lbl_status.pack(fill=tk.X, padx=12, pady=(0, 4))

        text_frame = tk.Frame(self, bg=BG)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 5))
        self.txt = tk.Text(
            text_frame,
            bg="#111827",
            fg=FG,
            insertbackground=FG,
            selectbackground="#334155",
            wrap="word",
            height=8,
            font=("Microsoft YaHei UI", 9),
            padx=8,
            pady=8,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            state="disabled",
        )
        scroll = tk.Scrollbar(text_frame, command=self.txt.yview)
        self.txt.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        configure_markdown_tags(self.txt, FG, MUTED, ACCENT)
        self.txt.tag_configure(
            "page_header",
            foreground=ACCENT,
            font=("Microsoft YaHei UI", 9, "bold"),
            spacing3=5,
        )
        self.txt.tag_configure(
            "page_error",
            foreground="#fca5a5",
            font=("Microsoft YaHei UI", 9),
        )

        nav = tk.Frame(self, bg=BG)
        nav.pack(fill=tk.X, padx=12, pady=(0, 8))
        self.btn_prev = self._make_button(nav, "◀ 上页", self._show_prev_page)
        self.btn_prev.pack(side=tk.LEFT)
        self.lbl_page_info = tk.Label(
            nav,
            textvariable=self.var_page_info,
            font=("Segoe UI", 8),
            fg=MUTED,
            bg=BG,
            width=7,
        )
        self.lbl_page_info.pack(side=tk.LEFT, padx=4)
        self.btn_next = self._make_button(nav, "下页 ▶", self._show_next_page)
        self.btn_next.pack(side=tk.LEFT)
        self.btn_clear = self._make_button(nav, "清空", self._clear_pages)
        self.btn_clear.pack(side=tk.RIGHT)

        self._render_display()

    def _add_field(
        self,
        parent,
        row: int,
        label: str,
        variable: tk.StringVar,
        show: Optional[str],
    ) -> tk.Entry:
        tk.Label(
            parent,
            text=label,
            font=("Segoe UI", 8),
            fg=MUTED,
            bg=BG,
            anchor="w",
            width=10,
        ).grid(row=row, column=0, sticky="w", pady=2)
        entry = tk.Entry(
            parent,
            textvariable=variable,
            show=show or "",
            font=("Segoe UI", 9),
            bg=EDIT_BG,
            fg=FG,
            insertbackground=FG,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
        )
        entry.grid(row=row, column=1, sticky="ew", padx=(8, 0), pady=2, ipady=2)
        return entry

    @staticmethod
    def _make_button(parent, text: str, command) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 8),
            fg=FG,
            bg="#3f3f46",
            activebackground="#52525b",
            activeforeground=FG,
            disabledforeground="#52525b",
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=3,
            pady=1,
            cursor="hand2",
            takefocus=0,
        )

    @staticmethod
    def _make_check(parent, text: str, variable: tk.BooleanVar, command) -> tk.Checkbutton:
        return tk.Checkbutton(
            parent,
            text=text,
            variable=variable,
            command=command,
            font=("Segoe UI", 8),
            fg=FG,
            bg=BG,
            activebackground=BG,
            activeforeground=FG,
            selectcolor="#3f3f46",
            highlightthickness=0,
            bd=0,
            padx=1,
            pady=0,
            cursor="hand2",
            takefocus=0,
        )

    # ------------------------------------------------------------------
    # Show / hide / placement
    # ------------------------------------------------------------------
    def is_visible(self) -> bool:
        return bool(self._visible)

    def show(self) -> None:
        self._visible = True
        try:
            self._panel_height = min(
                max(int(self.parent.winfo_height()) + 56, 680),
                max(500, self.winfo_screenheight() - 100),
            )
        except tk.TclError:
            pass
        self._ensure_space_left()
        self.reposition_left_of_main()
        self.deiconify()
        self.lift()
        try:
            self.attributes("-topmost", True)
        except tk.TclError:
            pass
        if self.on_visibility_change:
            self.on_visibility_change(True)
        # Keep the keyboard focus on the overlay so R/M/T/F/arrow shortcuts
        # continue to work immediately after opening the panel.
        try:
            self.after(60, self.parent.focus_set)
        except tk.TclError:
            pass
        self.after(80, self._maybe_auto_analyze)

    def _ensure_space_left(self) -> None:
        """Shift the main overlay right when needed so the panel fits left."""
        try:
            main_x = int(self.parent.winfo_rootx())
            main_y = int(self.parent.winfo_rooty())
            parent_width = int(self.parent.winfo_width())
            parent_height = int(self.parent.winfo_height())
            screen_w = int(self.winfo_screenwidth())
        except tk.TclError:
            return
        needed_x = self.PANEL_WIDTH + 24
        if main_x >= needed_x:
            return
        if needed_x + parent_width > screen_w:
            return
        try:
            self.parent.win_x = needed_x
            self.parent.win_y = main_y
            self.parent.geometry(
                f"{parent_width}x{parent_height}+{needed_x}+{main_y}"
            )
            self.parent.update_idletasks()
        except Exception:
            pass

    def hide(self) -> None:
        self._visible = False
        try:
            self.withdraw()
        except tk.TclError:
            pass
        if self.on_visibility_change:
            self.on_visibility_change(False)

    def _on_escape(self, event=None):
        self.hide()
        return "break"

    def reposition_left_of_main(self) -> None:
        """Place the panel to the left of the main overlay window."""
        try:
            main_x = int(self.parent.winfo_rootx())
            main_y = int(self.parent.winfo_rooty())
            screen_w = int(self.winfo_screenwidth())
            screen_h = int(self.winfo_screenheight())
        except tk.TclError:
            return
        width = self.PANEL_WIDTH
        height = self._panel_height
        x = main_x - width - 24
        if x < 0:
            x = 0
        if x + width > screen_w:
            x = max(0, screen_w - width)
        y = max(0, min(main_y, max(0, screen_h - height - 50)))
        self.geometry(f"{width}x{height}+{x}+{y}")

    # ------------------------------------------------------------------
    # Context / API helpers
    # ------------------------------------------------------------------
    def _settings(self) -> tuple[str, str, str, str]:
        return (
            self.var_base_url.get().strip(),
            self.var_api_key.get().strip(),
            self.var_model.get().strip(),
            self.var_proxy.get().strip(),
        )

    def _on_config_changed(self, *_args) -> None:
        self._config_touched = True

    def _missing_config_message(self) -> Optional[str]:
        base, _key, model, _proxy = self._settings()
        if not base:
            return "请先填写 Base URL"
        if not model:
            return "请先填写 Model"
        return None

    @staticmethod
    def _context_signature(context: Dict[str, Any]) -> tuple:
        return (
            context.get("fen"),
            context.get("engine_best_move"),
            context.get("engine_eval"),
            context.get("move_count"),
        )

    def _set_status(self, text: str, color: Optional[str] = None) -> None:
        self.var_status.set(text)
        if hasattr(self, "lbl_status"):
            self.lbl_status.configure(fg=color or ACCENT)

    # ------------------------------------------------------------------
    # Paginated display
    # ------------------------------------------------------------------
    def _render_display(self) -> None:
        try:
            self.txt.configure(state="normal")
            self.txt.delete("1.0", "end")
            if not self.pages:
                self.var_page_info.set("0 / 0")
                render_markdown(self.txt, PLACEHOLDER_TEXT)
            else:
                if self._page_index < 0 or self._page_index >= len(self.pages):
                    self._page_index = len(self.pages) - 1
                page = self.pages[self._page_index]
                self.var_page_info.set(f"{self._page_index + 1} / {len(self.pages)}")
                self.txt.insert(
                    "end",
                    f"第 {self._page_index + 1} / {len(self.pages)} 页 · {page['header']}\n",
                    ("page_header",),
                )
                if page.get("error"):
                    self.txt.insert(
                        "end", (page.get("content") or "").strip() + "\n", ("page_error",)
                    )
                else:
                    render_markdown(self.txt, page.get("content") or "")
            self.txt.configure(state="disabled")
            self.txt.yview_moveto(0.0)
        except tk.TclError:
            pass
        self._update_nav_buttons()

    def _update_nav_buttons(self) -> None:
        count = len(self.pages)
        has_pages = count > 0
        try:
            self.btn_prev.configure(
                state="normal" if has_pages and self._page_index > 0 else "disabled"
            )
            self.btn_next.configure(
                state="normal" if has_pages and self._page_index < count - 1 else "disabled"
            )
            self.btn_clear.configure(state="normal" if has_pages else "disabled")
            if not has_pages:
                self.var_page_info.set("0 / 0")
        except tk.TclError:
            pass

    def _add_page(
        self,
        kind: str,
        content: str,
        meta: Dict[str, Any],
        error: bool = False,
    ) -> None:
        if kind == "summary":
            header = f"全局棋谱总结 · 共 {meta.get('move_count', 0)} 步"
        else:
            side = meta.get("side_to_move", "")
            header = f"当前局面点评 · 第 {meta.get('move_count', 0)} 步 · 轮到{side}"
        if error:
            header += " · 请求失败"
        self.pages.append(
            {
                "kind": kind,
                "header": header,
                "content": content,
                "meta": meta,
                "error": error,
            }
        )
        self._page_index = len(self.pages) - 1
        self._render_display()

    def _show_prev_page(self) -> None:
        if self._page_index > 0:
            self._page_index -= 1
            self._render_display()

    def _show_next_page(self) -> None:
        if self._page_index < len(self.pages) - 1:
            self._page_index += 1
            self._render_display()

    def _clear_pages(self) -> None:
        self.pages.clear()
        self._page_index = -1
        self._pending_auto = False
        self._last_auto_signature = None
        # Ignore a response that is already in flight so it cannot repopulate
        # the pages after the user pressed Clear.
        if self._busy:
            self._current_request_id = None
            self._busy = False
        self._set_status("已清空 AI 输出", MUTED)
        self._render_display()

    # ------------------------------------------------------------------
    # Requesting
    # ------------------------------------------------------------------
    def _on_auto_toggle(self) -> None:
        if self.var_auto.get():
            self._last_auto_signature = None
            self._maybe_auto_analyze()
        else:
            self._pending_auto = False

    def notify_analysis_updated(self) -> None:
        """Called on the Tk main thread after a new Stockfish result."""
        if not self.is_visible() or not self.var_auto.get():
            return
        self._maybe_auto_analyze()

    def _maybe_auto_analyze(self) -> None:
        if not self.is_visible() or not self.var_auto.get():
            return
        if self._busy:
            self._pending_auto = True
            return
        if not self._config_touched:
            self._set_status("请先填写 API 配置（自动点评已开启）", MUTED)
            return
        missing = self._missing_config_message()
        if missing:
            self._set_status(missing, WARNING)
            return
        try:
            context = self.context_provider()
        except Exception as exc:
            self._set_status(f"无法读取当前局面：{exc}", WARNING)
            return
        if not context:
            return
        if context.get("is_sandbox"):
            # Auto commentary is intended for normal games; sandbox positions
            # can still be requested with the manual button.
            return
        if context.get("game_over"):
            self._set_status("对局已结束，可点击「总结全局棋谱」", MUTED)
            return
        if not context.get("engine_best_move"):
            self._set_status("等待 Stockfish 完成当前局面分析…", MUTED)
            return
        signature = self._context_signature(context)
        if signature == self._last_auto_signature:
            return
        if self._start_position_request(context, mark_auto=True):
            self._last_auto_signature = signature

    def _on_manual_analyze(self) -> None:
        self._config_touched = True
        if self._busy:
            self._set_status("已有请求进行中，请稍候…", WARNING)
            return
        missing = self._missing_config_message()
        if missing:
            self._set_status(missing, WARNING)
            return
        try:
            context = self.context_provider()
        except Exception as exc:
            self._set_status(f"无法读取当前局面：{exc}", WARNING)
            return
        if not context:
            self._set_status("当前没有可分析的局面", WARNING)
            return
        if context.get("game_over"):
            self._set_status("对局已结束，请用「总结全局棋谱」", MUTED)
            return
        if not context.get("engine_best_move"):
            self._set_status("等待 Stockfish 完成当前局面分析，请稍后再试", MUTED)
            return
        if self._start_position_request(context, mark_auto=True):
            self._last_auto_signature = self._context_signature(context)

    def _start_position_request(
        self, context: Dict[str, Any], mark_auto: bool
    ) -> bool:
        messages = build_position_messages(context)
        meta = {
            "move_count": context.get("move_count", 0),
            "side_to_move": context.get("side_to_move", ""),
            "fen": context.get("fen", ""),
        }
        return self._start_request("position", messages, meta)

    def _on_summary(self) -> None:
        self._config_touched = True
        if self._busy:
            self._set_status("已有请求进行中，请稍候…", WARNING)
            return
        missing = self._missing_config_message()
        if missing:
            self._set_status(missing, WARNING)
            return
        try:
            context = self.context_provider()
        except Exception as exc:
            self._set_status(f"无法读取当前棋谱：{exc}", WARNING)
            return
        if not context:
            self._set_status("当前没有可总结的棋谱", WARNING)
            return
        if not context.get("move_count"):
            self._set_status("还没有棋谱可供总结", WARNING)
            return
        messages = build_summary_messages(context)
        meta = {
            "move_count": context.get("move_count", 0),
            "fen": context.get("fen", ""),
        }
        self._start_request("summary", messages, meta)

    def _start_request(
        self, kind: str, messages: list[dict[str, str]], meta: Dict[str, Any]
    ) -> bool:
        missing = self._missing_config_message()
        if missing:
            self._set_status(missing, WARNING)
            return False
        base, key, model, proxy = self._settings()
        disable_thinking = bool(self.var_disable_thinking.get())
        self._request_seq += 1
        request_id = self._request_seq
        self._busy = True
        self._current_request_id = request_id
        self._set_status(
            "正在请求全局总结…" if kind == "summary" else "正在请求当前局面点评…",
            ACCENT,
        )
        worker = threading.Thread(
            target=self._request_worker,
            args=(
                request_id,
                kind,
                messages,
                base,
                key,
                model,
                proxy,
                meta,
                disable_thinking,
            ),
            daemon=True,
        )
        worker.start()
        return True

    def _request_worker(
        self,
        request_id: int,
        kind: str,
        messages: list[dict[str, str]],
        base: str,
        key: str,
        model: str,
        proxy: str,
        meta: Dict[str, Any],
        disable_thinking: bool,
    ) -> None:
        try:
            content = chat_completion(
                base,
                key,
                model,
                messages,
                proxy=proxy or None,
                disable_thinking=disable_thinking,
            )
            self._queue.put(("ok", request_id, kind, content, "", meta))
        except LLMError as exc:
            self._queue.put(("error", request_id, kind, "", str(exc), meta))
        except Exception as exc:
            self._queue.put(("error", request_id, kind, "", f"请求失败：{exc}", meta))

    def _poll_results(self) -> None:
        try:
            while True:
                try:
                    item = self._queue.get_nowait()
                except queue.Empty:
                    break
                self._handle_result(item)
        except Exception as exc:
            print(f"[LLM] result handling error: {exc}")
        try:
            self.after(100, self._poll_results)
        except tk.TclError:
            pass

    def _handle_result(self, item: tuple) -> None:
        status, request_id, kind, content, error, meta = item
        if request_id != self._current_request_id:
            return
        self._busy = False
        self._current_request_id = None
        if status == "ok":
            self._add_page(kind, content, meta)
            self._set_status("点评已更新" if kind == "position" else "全局总结已更新", ACCENT)
        else:
            self._add_page(kind, error, meta, error=True)
            self._set_status("请求失败，详情见当前页", WARNING)
        if self._pending_auto and self.is_visible() and self.var_auto.get():
            self._pending_auto = False
            try:
                self.after(80, self._maybe_auto_analyze)
            except tk.TclError:
                pass
        else:
            self._pending_auto = False
