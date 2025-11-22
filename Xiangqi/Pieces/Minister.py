from typing import List

from ..board import parse_coord, to_coord
from .Piece import Piece


class Minister(Piece):
    name = "minister"

    def possible_moves(self, board) -> List[str]:
        x, y = parse_coord(self.coord)
        moves: List[str] = []
        river_bound = 4  # red cannot go above 4 (rank 5 index), black cannot go below 5 (rank 6 index)

        for dx, dy in ((2, 2), (2, -2), (-2, 2), (-2, -2)):
            nx, ny = x + dx, y + dy
            # River rule
            if self.group == "red" and ny > river_bound:
                continue
            if self.group == "black" and ny < river_bound + 1:
                continue
            # Board bounds
            if nx < 0 or nx > 8 or ny < 0 or ny > 9:
                continue
            # Elephant eye must be empty
            eye_x, eye_y = x + dx // 2, y + dy // 2
            if board.piece_at(to_coord(eye_x, eye_y)):
                continue
            target = to_coord(nx, ny)
            target_piece = board.piece_at(target)
            if not target_piece or target_piece.group != self.group:
                moves.append(target)
        return moves

    def attacks(self, board, target: str) -> bool:
        return target in self.possible_moves(board)
