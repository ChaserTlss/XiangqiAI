import hashlib
from typing import List, Optional, Tuple

# Files a-i (0-8), ranks 1-10 (0-9 internally, 0 is rank 1)
FILES = ["a", "b", "c", "d", "e", "f", "g", "h", "i"]


def parse_coord(coord: str) -> Tuple[int, int]:
    """Convert 'e2' -> (file_idx, rank_idx); raises ValueError on bad input."""
    if not coord or len(coord) < 2:
        raise ValueError("Invalid coord")
    file_char = coord[0].lower()
    if file_char not in FILES:
        raise ValueError("Invalid file")
    try:
        rank_val = int(coord[1:])
    except ValueError as exc:
        raise ValueError("Invalid rank") from exc
    if rank_val < 1 or rank_val > 10:
        raise ValueError("Rank out of bounds")
    return FILES.index(file_char), rank_val - 1


def to_coord(file_idx: int, rank_idx: int) -> str:
    """Convert indices back to coordinate string."""
    if file_idx < 0 or file_idx >= len(FILES) or rank_idx < 0 or rank_idx > 9:
        raise ValueError("Out of bounds")
    return f"{FILES[file_idx]}{rank_idx + 1}"


def generate_board_id(pieces: List["Piece"], side_to_move: str) -> str:
    """Create a stable hash based on positions and side to move."""
    data = ";".join(
        f"{p.group}:{p.name}:{p.id}:{p.coord}" for p in sorted(pieces, key=lambda x: (x.group, x.name, x.id))
    )
    payload = f"{data}|{side_to_move}"
    return hashlib.sha256(payload.encode("ascii")).hexdigest()

from .Pieces.Piece import Piece

class Board:
    """Board state and helper operations."""

    def __init__(self, pieces: List[Piece], side_to_move: str = "red", turn: int = 1):
        self.pieces = pieces
        self.side_to_move = side_to_move
        self.turn = turn
        self.board_id = generate_board_id(self.pieces, self.side_to_move)

    @staticmethod
    def initial_setup() -> "Board":
        from .Pieces.General import General
        from .Pieces.Advisor import Advisor
        from .Pieces.Minister import Minister
        from .Pieces.Knight import Knight
        from .Pieces.Chariot import Chariot
        from .Pieces.Cannon import Cannon
        from .Pieces.Soldier import Soldier
        from .Pieces.Piece import Piece

        pieces: List[Piece] = []

        # Red back rank (rank 1)
        pieces.append(Chariot("red", "a1", 1))
        pieces.append(Knight("red", "b1", 1))
        pieces.append(Minister("red", "c1", 1))
        pieces.append(Advisor("red", "d1", 1))
        pieces.append(General("red", "e1", 1))
        pieces.append(Advisor("red", "f1", 2))
        pieces.append(Minister("red", "g1", 2))
        pieces.append(Knight("red", "h1", 2))
        pieces.append(Chariot("red", "i1", 2))
        # Red cannons and soldiers
        pieces.append(Cannon("red", "b3", 1))
        pieces.append(Cannon("red", "h3", 2))
        pieces.append(Soldier("red", "a4", 1))
        pieces.append(Soldier("red", "c4", 2))
        pieces.append(Soldier("red", "e4", 3))
        pieces.append(Soldier("red", "g4", 4))
        pieces.append(Soldier("red", "i4", 5))

        # Black back rank (rank 10)
        pieces.append(Chariot("black", "a10", 1))
        pieces.append(Knight("black", "b10", 1))
        pieces.append(Minister("black", "c10", 1))
        pieces.append(Advisor("black", "d10", 1))
        pieces.append(General("black", "e10", 1))
        pieces.append(Advisor("black", "f10", 2))
        pieces.append(Minister("black", "g10", 2))
        pieces.append(Knight("black", "h10", 2))
        pieces.append(Chariot("black", "i10", 2))
        # Black cannons and soldiers
        pieces.append(Cannon("black", "b8", 1))
        pieces.append(Cannon("black", "h8", 2))
        pieces.append(Soldier("black", "a7", 1))
        pieces.append(Soldier("black", "c7", 2))
        pieces.append(Soldier("black", "e7", 3))
        pieces.append(Soldier("black", "g7", 4))
        pieces.append(Soldier("black", "i7", 5))

        return Board(pieces=pieces, side_to_move="red", turn=1)

    def clone(self) -> "Board":
        cloned = []
        for p in self.pieces:
            # Recreate instance of same class
            cloned.append(p.__class__(p.group, p.coord, p.id))
        return Board(cloned, self.side_to_move, self.turn)

    def piece_at(self, coord: str) -> Optional[Piece]:
        for p in self.pieces:
            if p.coord == coord:
                return p
        return None

    def move_piece(self, piece: Piece, dest: str) -> None:
        target_piece = self.piece_at(dest)
        if target_piece and target_piece.group == piece.group:
            raise ValueError("Cannot capture own piece")
        # Remove captured
        if target_piece:
            self.pieces.remove(target_piece)
        piece.coord = dest
        # Update board info
        self.side_to_move = "black" if self.side_to_move == "red" else "red"
        self.turn += 1
        self.board_id = generate_board_id(self.pieces, self.side_to_move)

    def general_coord(self, group: str) -> Optional[str]:
        for p in self.pieces:
            if p.name == "general" and p.group == group:
                return p.coord
        return None

    def is_in_check(self, group: str) -> bool:
        """Return True if the given group is under attack."""
        general_pos = self.general_coord(group)
        if not general_pos:
            return True
        for p in self.pieces:
            if p.group != group and p.attacks(self, general_pos):
                return True
        return False

    def legal_moves_for_piece(self, piece: Piece) -> List[str]:
        moves = []
        for dest in piece.possible_moves(self):
            clone = self.clone()
            cloned_piece = clone.piece_at(piece.coord)
            if cloned_piece is None:
                continue
            # Apply move
            try:
                clone._apply_move_without_turn(cloned_piece, dest)
            except ValueError:
                continue
            if not clone.is_in_check(piece.group):
                moves.append(dest)
        return moves

    def _apply_move_without_turn(self, piece: Piece, dest: str) -> None:
        """Apply move without flipping side/turn (used for simulation)."""
        target_piece = self.piece_at(dest)
        if target_piece and target_piece.group == piece.group:
            raise ValueError("Cannot capture own piece")
        if target_piece:
            self.pieces.remove(target_piece)
        piece.coord = dest

    def any_legal_moves(self, group: str) -> bool:
        for p in self.pieces:
            if p.group != group:
                continue
            if self.legal_moves_for_piece(p):
                return True
        return False
