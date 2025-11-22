import json
import os
import uuid
from datetime import datetime, timezone
from typing import Dict

from Xiangqi.board import Board


class GameSession:
    def __init__(self, game_id: str, allow_turn_back: bool, board: Board, mode: str = "play"):
        self.game_id = game_id
        self.allow_turn_back = allow_turn_back
        self.mode = mode  # play|recall|red_win|black_win|draw
        self.boards = [board]
        self.moves = []
        self.current_index = 0
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.result = "ongoing"

    @property
    def board(self) -> Board:
        return self.boards[self.current_index]

    def push_board(self, board: Board, move_record: dict) -> None:
        self.boards = self.boards[: self.current_index + 1]
        self.moves = self.moves[: self.current_index]
        self.boards.append(board)
        self.moves.append(move_record)
        self.current_index += 1


class GlobalState:
    def __init__(self, history_dir: str):
        self.history_dir = history_dir
        os.makedirs(self.history_dir, exist_ok=True)
        self.sessions: Dict[str, GameSession] = {}

    def new_game(self, allow_turn_back: bool) -> GameSession:
        game_id = uuid.uuid4().hex
        session = GameSession(game_id=game_id, allow_turn_back=allow_turn_back, board=Board.initial_setup())
        self.sessions[game_id] = session
        return session

    def add_session(self, session: GameSession) -> None:
        self.sessions[session.game_id] = session

    def get_session(self, game_id: str) -> GameSession:
        if game_id not in self.sessions:
            raise KeyError("Unknown gameID")
        return self.sessions[game_id]

    def history_path(self, game_id: str) -> str:
        return os.path.join(self.history_dir, f"{game_id}.json")

    def save_history(self, session: GameSession) -> None:
        data = {
            "gameID": session.game_id,
            "allowTurnBack": session.allow_turn_back,
            "createdAt": session.created_at,
            "initial": board_to_payload(session.boards[0], session.game_id, session.mode, message=None),
            "moves": session.moves,
            "result": session.result,
        }
        with open(self.history_path(session.game_id), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_history(self, game_id: str) -> GameSession:
        path = self.history_path(game_id)
        if not os.path.exists(path):
            raise FileNotFoundError("gameID not found")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        session = payload_to_session(data)
        self.sessions[game_id] = session
        return session


def board_to_payload(board: Board, game_id: str, mode: str, message: str = None) -> dict:
    return {
        "type": "board",
        "gameID": game_id,
        "boardID": board.board_id,
        "mode": mode,
        "sideToMove": board.side_to_move,
        "turn": board.turn,
        "pieces": [
            {"piece": p.name, "group": p.group, "id": p.id, "coord": p.coord} for p in board.pieces
        ],
        "message": message or "",
    }


def payload_to_board(payload: dict) -> Board:
    from Xiangqi.Pieces.General import General
    from Xiangqi.Pieces.Advisor import Advisor
    from Xiangqi.Pieces.Minister import Minister
    from Xiangqi.Pieces.Knight import Knight
    from Xiangqi.Pieces.Chariot import Chariot
    from Xiangqi.Pieces.Cannon import Cannon
    from Xiangqi.Pieces.Soldier import Soldier

    cls_map = {
        "general": General,
        "advisor": Advisor,
        "minister": Minister,
        "knight": Knight,
        "chariot": Chariot,
        "cannon": Cannon,
        "soldier": Soldier,
    }
    pieces = []
    for item in payload.get("pieces", []):
        piece_type = item["piece"]
        cls = cls_map[piece_type]
        pieces.append(cls(item["group"], item["coord"], item["id"]))
    side_to_move = payload.get("sideToMove", "red")
    turn = payload.get("turn", 1)
    board = Board(pieces=pieces, side_to_move=side_to_move, turn=turn)
    return board


def payload_to_session(data: dict) -> GameSession:
    game_id = data["gameID"]
    allow_turn_back = data.get("allowTurnBack", True)
    created_at = data.get("createdAt")
    initial_board_payload = data["initial"]
    board = payload_to_board(initial_board_payload)
    session = GameSession(game_id=game_id, allow_turn_back=allow_turn_back, board=board, mode="play")
    if created_at:
        session.created_at = created_at
    # Rebuild moves
    for move in data.get("moves", []):
        from_coord = move["from"]
        to_coord = move["to"]
        side = move["side"]
        # Recompute board by applying moves sequentially
        current_board = session.board.clone()
        piece = current_board.piece_at(from_coord)
        if not piece or piece.group != side:
            break
        if to_coord not in piece.possible_moves(current_board):
            break
        current_board.move_piece(piece, to_coord)
        session.push_board(current_board, move_record=move)
    session.result = data.get("result", "ongoing")
    if session.result != "ongoing":
        session.mode = session.result if session.result.startswith("red_") or session.result.startswith("black_") else "draw"
    return session
