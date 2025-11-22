from typing import List

from ..board import parse_coord, to_coord
from .Piece import Piece


class Soldier(Piece):
    name = "soldier"

    def possible_moves(self, board) -> List[str]:
        x, y = parse_coord(self.coord)
        moves: List[str] = []
        forward = 1 if self.group == "red" else -1
        river_crossed = y >= 5 if self.group == "red" else y <= 4

        candidates = [(0, forward)]
        if river_crossed:
            candidates.extend([(-1, 0), (1, 0)])

        for dx, dy in candidates:
            nx, ny = x + dx, y + dy
            if nx < 0 or nx > 8 or ny < 0 or ny > 9:
                continue
            target = to_coord(nx, ny)
            target_piece = board.piece_at(target)
            if not target_piece or target_piece.group != self.group:
                moves.append(target)
        return moves

    def attacks(self, board, target: str) -> bool:
        return target in self.possible_moves(board)
