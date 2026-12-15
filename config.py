"""
Global configuration and constants for the Chess Assistant overlay.
"""
import os
import sys

def get_resource_path(relative_path: str) -> str:
    """Get absolute path to resource, works for dev and for PyInstaller bundled exe."""
    # 1. PyInstaller bundled temp directory
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        bundle_path = os.path.join(sys._MEIPASS, relative_path)
        if os.path.exists(bundle_path):
            return bundle_path
    # 2. Next to the compiled .exe
    if getattr(sys, 'frozen', False):
        exe_dir = os.path.dirname(sys.executable)
        exe_path = os.path.join(exe_dir, relative_path)
        if os.path.exists(exe_path):
            return exe_path
    # 3. Source directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    src_path = os.path.join(base_dir, relative_path)
    if os.path.exists(src_path):
        return src_path
    return os.path.join(base_dir, relative_path)


# Resources
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STOCKFISH_PATH = get_resource_path("stockfish-windows-x86-64-avx2.exe")
LOGO_PNG_PATH = get_resource_path("logo.png")
LOGO_ICO_PATH = get_resource_path("logo.ico")

# Window Dimensions & Positions
DEFAULT_WINDOW_WIDTH = 560
STATUS_BAR_HEIGHT = 88
DEFAULT_BOARD_HEIGHT = 560
DEFAULT_WINDOW_HEIGHT = STATUS_BAR_HEIGHT + DEFAULT_BOARD_HEIGHT

# Alpha transparency (0.0 fully transparent -> 1.0 fully opaque)
DEFAULT_WINDOW_ALPHA = 0.88
MIN_WINDOW_ALPHA = 0.25
MAX_WINDOW_ALPHA = 1.0
MIN_BOARD_SIZE = 240
MAX_BOARD_SIZE = 1200

# Colors
COLOR_STATUS_BG = "#18181b"          # Slate dark for top status bar
COLOR_STATUS_TEXT = "#f4f4f5"        # Main text
COLOR_STATUS_ACCENT = "#38bdf8"      # Light blue accent
COLOR_STATUS_MUTED = "#94a3b8"       # Subtle gray text
COLOR_STATUS_SUCCESS = "#4ade80"     # Green for AI ready/best move
COLOR_STATUS_WARNING = "#facc15"     # Yellow for warnings/sandbox

COLOR_BOARD_BG = "#3b2a1c"           # Canvas background (matches grid line color)
COLOR_BOARD_LINE = "#3b2a1c"         # Board grid lines (dark walnut)
COLOR_SQUARE_LIGHT = "#ead7b4"       # Light square (warm cream)
COLOR_SQUARE_DARK = "#a97a56"        # Dark square (walnut)
COLOR_HIGHLIGHT_FROM = "#15803d"     # AI move source highlight
COLOR_HIGHLIGHT_TO = "#1d4ed8"       # AI move target highlight
COLOR_ARROW = "#dc2626"              # Best move arrow color
COLOR_SELECTED = "#f59e0b"           # Selected piece highlight

# Piece Unicode Characters
UNICODE_PIECES = {
    # White pieces
    'P': '♙',
    'N': '♘',
    'B': '♗',
    'R': '♖',
    'Q': '♕',
    'K': '♔',
    # Black pieces
    'p': '♟',
    'n': '♞',
    'b': '♝',
    'r': '♜',
    'q': '♛',
    'k': '♚',
}

# Solid Unicode glyphs used for BOTH colors so the fill color alone decides the
# side.  A solid white silhouette with a thick dark outline and a solid black
# silhouette with a thick light outline are much easier to tell apart on a busy
# web board than the original hollow white glyphs + near-black black glyphs.
UNICODE_SOLID_PIECES = {
    'P': '♟', 'N': '♞', 'B': '♝', 'R': '♜', 'Q': '♛', 'K': '♚',
    'p': '♟', 'n': '♞', 'b': '♝', 'r': '♜', 'q': '♛', 'k': '♚',
}

# Piece Colors
COLOR_WHITE_PIECE = "#ffffff"
COLOR_BLACK_PIECE = "#101010"
COLOR_WHITE_PIECE_OUTLINE = "#111827"
COLOR_BLACK_PIECE_OUTLINE = "#f8fafc"
COLOR_PIECE_OUTLINE = "#000000"      # Kept for backwards compatibility

# Overlay colors (attack-risk layer / move-gain layer)
COLOR_RISK_LOW = "#facc15"           # Low risk (yellow)
COLOR_RISK_HIGH = "#ef4444"          # High risk (red)
COLOR_GAIN_TIERS = (
    "#22c55e",                        # Best / near-best (green)
    "#84cc16",                        # Slight loss (lime)
    "#eab308",                        # Moderate loss (yellow)
    "#f97316",                        # Bad (orange)
    "#ef4444",                        # Blunder (red)
)
COLOR_GAIN_PENDING = "#0ea5e9"       # Candidate squares while engine is thinking
COLOR_OVERLAY_TEXT = "#ffffff"
COLOR_OVERLAY_TEXT_OUTLINE = "#111827"

# Engine Analysis Settings
ENGINE_DEFAULT_DEPTH = 15
ENGINE_TIME_LIMIT_MS = 500
ENGINE_THREADS = 2
# Per-candidate depth while scoring the legal destinations of the selected piece.
# Twelve plies is plenty to rank the moves of one piece while staying responsive.
ENGINE_MOVE_EVAL_DEPTH = 12
