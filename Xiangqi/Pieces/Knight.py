from typing import List

from ..board import parse_coord, to_coord
from .Piece import Piece


class Knight(Piece):
    name = "knight"

    def possible_moves(self, board) -> List[str]:
        x, y = parse_coord(self.coord)
        moves: List[str] = []
        # Knight leg positions and final deltas
        candidates = [
            ((1, 0), (2, 1)),
            ((1, 0), (2, -1)),
            ((-1, 0), (-2, 1)),
            ((-1, 0), (-2, -1)),
            ((0, 1), (1, 2)),
            ((0, 1), (-1, 2)),
            ((0, -1), (1, -2)),
            ((0, -1), (-1, -2)),
        ]
        for leg, jump in candidates:
            lx, ly = x + leg[0], y + leg[1]
            if lx < 0 or lx > 8 or ly < 0 or ly > 9:
                continue
            if board.piece_at(to_coord(lx, ly)):
                continue
            nx, ny = x + jump[0], y + jump[1]
            if nx < 0 or nx > 8 or ny < 0 or ny > 9:
                continue
            target = to_coord(nx, ny)
            target_piece = board.piece_at(target)
            if not target_piece or target_piece.group != self.group:
                moves.append(target)
        return moves

    def attacks(self, board, target: str) -> bool:
        return target in self.possible_moves(board)
