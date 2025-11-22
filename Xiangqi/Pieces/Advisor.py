from typing import List

from ..board import parse_coord, to_coord
from .Piece import Piece


class Advisor(Piece):
    name = "advisor"

    def possible_moves(self, board) -> List[str]:
        x, y = parse_coord(self.coord)
        moves: List[str] = []
        palace_files = range(3, 6)  # d-f
        palace_ranks = range(0, 3) if self.group == "red" else range(7, 10)

        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            nx, ny = x + dx, y + dy
            if nx in palace_files and ny in palace_ranks:
                target = to_coord(nx, ny)
                target_piece = board.piece_at(target)
                if not target_piece or target_piece.group != self.group:
                    moves.append(target)
        return moves

    def attacks(self, board, target: str) -> bool:
        return target in self.possible_moves(board)
