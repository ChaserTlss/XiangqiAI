import json
from typing import Any, Dict, List

from Xiangqi.board import Board, parse_coord
from Xiangqi.Controller.GlobalState import GlobalState, board_to_payload


class FlowMachine:
    def __init__(self, state: GlobalState):
        self.state = state

    def process(self, command: Dict[str, Any]) -> List[Dict[str, Any]]:
        cmd = command.get("command")
        if not cmd:
            return [self._exception(None, "Missing command")]
        try:
            if cmd == "set":
                return self._handle_set(command)
            if cmd == "recall":
                return self._handle_recall(command)
            if cmd == "move":
                return self._handle_move(command)
            if cmd == "turn":
                return self._handle_turn(command)
            if cmd == "display":
                return self._handle_display(command)
            else:
                return [self._exception(command.get("gameID"), f"Unknown command {cmd}")]
        except Exception as exc:
            return [self._exception(command.get("gameID"), str(exc))]

    def _handle_set(self, command: Dict[str, Any]) -> List[Dict[str, Any]]:
        allow_turn_back_val = command.get("allowTurnBack", True)
        if isinstance(allow_turn_back_val, str):
            allow_turn_back = allow_turn_back_val.lower() == "true"
        else:
            allow_turn_back = bool(allow_turn_back_val)
        board_id_param = command.get("boardID", 0)
        if str(board_id_param) not in ("0", "0.0"):
            return [self._exception(None, "Starting from boardID not supported in v1")]
        session = self.state.new_game(allow_turn_back=allow_turn_back)
        session.mode = "play"
        events = [
            {"type": "gameID", "gameID": session.game_id, "mode": "play"},
            board_to_payload(session.board, session.game_id, session.mode),
        ]
        self.state.save_history(session)
        return events

    def _handle_recall(self, command: Dict[str, Any]) -> List[Dict[str, Any]]:
        game_id = command.get("gameID")
        if not game_id:
            return [self._exception(None, "Missing gameID")]
        session = self.state.load_history(game_id)
        session.mode = "recall"
        session.current_index = len(session.boards) - 1
        self.state.add_session(session)
        events = [
            {"type": "gameID", "gameID": session.game_id, "mode": "recall"},
            board_to_payload(session.board, session.game_id, "recall"),
        ]
        return events

    def _handle_move(self, command: Dict[str, Any]) -> List[Dict[str, Any]]:
        game_id = command.get("gameID")
        if not game_id:
            return [self._exception(None, "Missing gameID")]
        session = self.state.get_session(game_id)
        if session.mode not in ("play",):
            return [self._exception(game_id, "Cannot move: game not in play mode")]
        from_coord = command.get("from")
        to_coord = command.get("to")
        if not from_coord or not to_coord:
            return [self._exception(game_id, "Missing from/to")]
        try:
            parse_coord(from_coord)
            parse_coord(to_coord)
        except ValueError as exc:
            return [self._exception(game_id, f"Invalid coordinate: {exc}")]

        working_board = session.board.clone()
        piece = working_board.piece_at(from_coord)
        if not piece:
            return [self._exception(game_id, "No piece at from square")]
        if piece.group != working_board.side_to_move:
            return [self._exception(game_id, "Not this side's turn")]
        legal_moves = working_board.legal_moves_for_piece(piece)
        if to_coord not in legal_moves:
            return [self._exception(game_id, "Illegal move")]

        # Apply move on new board
        piece = working_board.piece_at(from_coord)
        working_board.move_piece(piece, to_coord)

        mode = "play"
        result = "ongoing"
        opponent = working_board.side_to_move
        # Victory by capture
        if not working_board.general_coord(opponent):
            mode = f"{piece.group}_win"
            result = mode
        else:
            in_check = working_board.is_in_check(opponent)
            has_moves = working_board.any_legal_moves(opponent)
            if in_check and not has_moves:
                mode = f"{piece.group}_win"
                result = mode
            elif not in_check and not has_moves:
                mode = "draw"
                result = "draw"

        # Repetition draw
        counts = {}
        for b in session.boards:
            counts[b.board_id] = counts.get(b.board_id, 0) + 1
        counts[working_board.board_id] = counts.get(working_board.board_id, 0) + 1
        if counts[working_board.board_id] >= 3 and mode == "play":
            mode = "draw"
            result = "draw"

        session.mode = mode
        session.result = result if result != "ongoing" else session.result
        move_record = {"boardID": working_board.board_id, "from": from_coord, "to": to_coord, "side": piece.group}
        session.push_board(working_board, move_record=move_record)
        self.state.save_history(session)
        return [board_to_payload(working_board, game_id, mode)]

    def _handle_turn(self, command: Dict[str, Any]) -> List[Dict[str, Any]]:
        game_id = command.get("gameID")
        if not game_id:
            return [self._exception(None, "Missing gameID")]
        session = self.state.get_session(game_id)
        delta = command.get("delta")
        if not isinstance(delta, int):
            return [self._exception(game_id, "delta must be int")]
        if session.mode == "play":
            if not session.allow_turn_back and delta < 0:
                return [self._exception(game_id, "Turn back not allowed")]
            if delta % 2 == 0:
                return [self._exception(game_id, "delta must be odd in play mode")]
        new_index = session.current_index + delta
        if new_index < 0 or new_index >= len(session.boards):
            return [self._exception(game_id, "Turn out of bounds")]
        session.current_index = new_index
        mode = session.mode if session.mode != "play" else "play"
        return [board_to_payload(session.board, game_id, mode)]

    def _handle_display(self, command: Dict[str, Any]) -> List[Dict[str, Any]]:
        game_id = command.get("gameID")
        if not game_id:
            return [self._exception(None, "Missing gameID")]
        session = self.state.get_session(game_id)
        return [board_to_payload(session.board, game_id, session.mode)]

    @staticmethod
    def _exception(game_id: str, message: str) -> Dict[str, Any]:
        return {"type": "exception", "gameID": game_id or "", "context": message, "mode": "interrupt"}
