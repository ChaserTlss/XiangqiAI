from typing import List, TYPE_CHECKING

from ..board import Board

class Piece:
    """Base piece with shared helpers."""

    name: str

    def __init__(self, group: str, coord: str, id: int):
        self.group = group  # 'red' or 'black'
        self.coord = coord
        self.id = id

    def possible_moves(self, board: "Board") -> List[str]:
        raise NotImplementedError

    def attacks(self, board: "Board", target: str) -> bool:
        """Return True if this piece can capture target square given board occupancy."""
        return target in self.possible_moves(board)
