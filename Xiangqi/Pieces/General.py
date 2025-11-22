from typing import List

from ..board import parse_coord, to_coord, FILES
from .Piece import Piece


class General(Piece):
    name = "general"

    def possible_moves(self, board) -> List[str]:
        x, y = parse_coord(self.coord)
        moves: List[str] = []
        palace_files = range(3, 6)  # d-f
        palace_ranks = range(0, 3) if self.group == "red" else range(7, 10)

        def add_if_valid(nx: int, ny: int) -> None:
            if nx in palace_files and ny in palace_ranks:
                target = to_coord(nx, ny)
                target_piece = board.piece_at(target)
                if not target_piece or target_piece.group != self.group:
                    moves.append(target)

        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            add_if_valid(x + dx, y + dy)

        # Flying general capture
        opp_general = board.general_coord("black" if self.group == "red" else "red")
        if opp_general:
            ox, oy = parse_coord(opp_general)
            if ox == x:
                blocked = False
                step = 1 if oy > y else -1
                for ny in range(y + step, oy, step):
                    if board.piece_at(to_coord(x, ny)):
                        blocked = True
                        break
                if not blocked:
                    moves.append(opp_general)
        return moves

    def attacks(self, board, target: str) -> bool:
        return target in self.possible_moves(board)
