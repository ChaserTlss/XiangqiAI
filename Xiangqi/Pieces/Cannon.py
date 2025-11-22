from typing import List

from ..board import parse_coord, to_coord
from .Piece import Piece


class Cannon(Piece):
    name = "cannon"

    def possible_moves(self, board) -> List[str]:
        x, y = parse_coord(self.coord)
        moves: List[str] = []
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            # Non-capturing moves until blocked
            while 0 <= nx <= 8 and 0 <= ny <= 9:
                target = to_coord(nx, ny)
                target_piece = board.piece_at(target)
                if target_piece:
                    break
                moves.append(target)
                nx += dx
                ny += dy
            # Capture over exactly one screen
            nx += dx
            ny += dy
            while 0 <= nx <= 8 and 0 <= ny <= 9:
                target = to_coord(nx, ny)
                target_piece = board.piece_at(target)
                if target_piece:
                    if target_piece.group != self.group:
                        moves.append(target)
                    break
                nx += dx
                ny += dy
        return moves

    def attacks(self, board, target: str) -> bool:
        tx, ty = parse_coord(target)
        x, y = parse_coord(self.coord)
        if x != tx and y != ty:
            return False
        dx = 0 if x == tx else (1 if tx > x else -1)
        dy = 0 if y == ty else (1 if ty > y else -1)
        nx, ny = x + dx, y + dy
        screens = 0
        while 0 <= nx <= 8 and 0 <= ny <= 9:
            coord = to_coord(nx, ny)
            if coord == target:
                if screens == 1:
                    target_piece = board.piece_at(coord)
                    return target_piece is None or target_piece.group != self.group
                return False
            if board.piece_at(coord):
                screens += 1
                if screens > 1:
                    return False
            nx += dx
            ny += dy
        return False
