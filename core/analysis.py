"""
Pure-Python board analysis helpers used by the overlay layers.

Two independent pieces of information are produced here:

* ``compute_attack_map``: for the side that is about to move, which squares are
  attacked by the opponent, how many enemy pieces attack them and how dangerous
  that is for the defending side.
* ``get_legal_moves_from`` / ``group_move_scores``: the legal destinations of a
  selected piece and the engine's score for each destination after the move.

The module deliberately has no Tkinter or engine dependencies so the logic can
be unit-tested quickly and reused from other front ends.
"""
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import chess


# Material values in pawn units.  The king value is only used to make checks
# and king-controlled squares stand out; the king is never actually captured.
PIECE_VALUES: Dict[int, float] = {
    chess.PAWN: 1.0,
    chess.KNIGHT: 3.0,
    chess.BISHOP: 3.0,
    chess.ROOK: 5.0,
    chess.QUEEN: 9.0,
    chess.KING: 20.0,
}

# A king can only attack adjacent squares and can never be won like a normal
# piece, so its "attacking value" is deliberately much smaller than the value
# of a king that is itself under attack/check.
ATTACKER_KING_VALUE = 4.0

# A risk raw value of this many pawns maps to the strongest (red) tint.
RISK_SATURATION = 16.0

# Engine mate scores are mapped to a very large cp-equivalent number so two
# moves can be compared without special-casing every call site.
MATE_SCORE = 3_000_000
MATE_STEP = 1_000


@dataclass(frozen=True)
class SquareRisk:
    """Attack information for one square, relative to the defending side."""

    square: int
    attacker_count: int
    attacker_value: float
    occupant_value: float
    risk: float  # 0.0 (harmless) .. 1.0 (very dangerous)


@dataclass(frozen=True)
class MoveScore:
    """Engine score of one candidate move, always from the mover's perspective."""

    move: str
    to_square: int
    cp: Optional[int] = None
    mate: Optional[int] = None

    @property
    def sort_key(self) -> float:
        return score_sort_key(self.cp, self.mate)

    @property
    def label(self) -> str:
        return format_score(self.cp, self.mate)


def score_sort_key(cp: Optional[int], mate: Optional[int]) -> float:
    """Return a comparable number. Positive mate is best, negative mate worst."""
    if mate is not None:
        if mate > 0:
            # M1 > M2 > ... > any conversion score
            return float(MATE_SCORE - mate * MATE_STEP)
        # -M1 is worse than -M2.  More negative m gives a larger (better) key.
        return float(-MATE_SCORE - mate * MATE_STEP)
    return float(cp if cp is not None else 0)


def format_score(cp: Optional[int], mate: Optional[int], decimals: int = 2) -> str:
    """Format an engine score for a small board badge (mover's perspective)."""
    if mate is not None:
        return f"M{mate}" if mate > 0 else f"-M{abs(mate)}"
    if cp is None:
        return "?"
    return f"{cp / 100.0:+.{decimals}f}"


def quality_tier(
    cp: Optional[int],
    mate: Optional[int],
    best_cp: Optional[int],
    best_mate: Optional[int],
) -> int:
    """
    Map a candidate score to a 0..4 quality tier (0 = best, 4 = blunder).

    The tier is relative to the best candidate destination, not to the
    absolute evaluation, so a move that throws away most of the advantage is
    coloured as a mistake even if the final position is still slightly better.
    """
    if mate is not None:
        if mate > 0:
            return 0
        return 4

    if best_mate is not None:
        if best_mate > 0:
            # A forced mate for the mover was available; any normal move is
            # clearly inferior, even if it still evaluates well.
            return 2
        # The mover was getting mated along the best line; a quiet move that
        # avoids the forced mate is an improvement.
        return 0

    if cp is None:
        return 2

    delta = cp - (best_cp if best_cp is not None else 0)
    if delta >= -20:
        return 0
    if delta >= -75:
        return 1
    if delta >= -200:
        return 2
    if delta >= -500:
        return 3
    return 4


def compute_attack_map(
    board: chess.Board, defender_color: chess.Color
) -> Dict[int, SquareRisk]:
    """
    Return attack-risk information for every relevant square.

    ``defender_color`` is the side that is considering a move (normally
    ``board.turn``).  Each square that is either empty or occupied by a
    defending piece and attacked by at least one enemy piece is included.
    Squares occupied by the attacking side are skipped: the enemy attacking
    its own piece is not a threat.
    """
    attacker_color = not defender_color
    result: Dict[int, SquareRisk] = {}

    for square in chess.SQUARES:
        occupant = board.piece_at(square)
        if occupant is not None and occupant.color == attacker_color:
            continue

        attackers = board.attackers(attacker_color, square)
        if not attackers:
            continue

        attacker_value = 0.0
        for attacker_sq in attackers:
            attacker = board.piece_at(attacker_sq)
            if attacker is not None:
                if attacker.piece_type == chess.KING:
                    attacker_value += ATTACKER_KING_VALUE
                else:
                    attacker_value += PIECE_VALUES.get(attacker.piece_type, 0.0)

        occupant_value = 0.0
        if occupant is not None and occupant.color == defender_color:
            occupant_value = PIECE_VALUES.get(occupant.piece_type, 0.0)

        raw_risk = attacker_value + occupant_value
        risk = min(1.0, raw_risk / RISK_SATURATION)
        result[square] = SquareRisk(
            square=square,
            attacker_count=len(attackers),
            attacker_value=attacker_value,
            occupant_value=occupant_value,
            risk=risk,
        )

    return result


def get_legal_moves_from(
    board: chess.Board, from_square: Tuple[int, int]
) -> List[chess.Move]:
    """
    Return legal moves starting at (file, rank) for the side to move.

    An illegal custom/sandbox position can make python-chess raise; callers
    get an empty list instead of an exception.  The overlay must never crash
    because a user dragged pieces into impossible positions.
    """
    file_idx, rank_idx = from_square
    if not (0 <= file_idx <= 7 and 0 <= rank_idx <= 7):
        return []

    try:
        if not board.is_valid():
            return []
        square = chess.square(file_idx, rank_idx)
        piece = board.piece_at(square)
        if piece is None or piece.color != board.turn:
            return []
        return [move for move in board.legal_moves if move.from_square == square]
    except Exception:
        return []


def group_move_scores(top_moves: Optional[List[dict]]) -> Dict[int, MoveScore]:
    """
    Collapse engine MultiPV entries to one best score per destination square.

    Promotions produce several moves to the same destination (``e7e8q``,
    ``e7e8r``, ...).  Only the best-scoring one is shown on the board; that is
    also the move the overlay would prefer to execute.  The dictionary key is
    the python-chess square index of the destination.
    """
    result: Dict[int, MoveScore] = {}
    if not top_moves:
        return result

    for entry in top_moves:
        if not isinstance(entry, dict):
            continue
        uci = entry.get("Move") or entry.get("move")
        if not uci:
            continue
        cp = entry.get("Centipawn", entry.get("centipawn"))
        mate = entry.get("Mate", entry.get("mate"))
        try:
            move = chess.Move.from_uci(str(uci))
        except Exception:
            continue
        candidate = MoveScore(
            move=str(uci),
            to_square=move.to_square,
            cp=int(cp) if cp is not None else None,
            mate=int(mate) if mate is not None else None,
        )
        previous = result.get(candidate.to_square)
        if previous is None or candidate.sort_key > previous.sort_key:
            result[candidate.to_square] = candidate

    return result
