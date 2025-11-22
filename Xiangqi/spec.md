Xiangqi Engine Specification
============================

Purpose
-------
- Define an implementable architecture for the Xiangqi engine (Python only).
- Standardize the JSON protocol, state machine, and history format for the engine.

Architecture Overview
---------------------
- Component: Engine (Python).
- Communication: JSON messages via stdin/stdout and optional named pipes; all messages follow this spec.
- Core modules:
  - `Controller/FlowMachine.py`: game state machine and command routing.
  - `Controller/GlobalState.py`: session registry, configuration, history handles.
  - `Pieces/*.py`: piece behaviors and legality checks.
  - `History/`: persistent storage (one file per game).
  - `Xiangqi.py`: entrypoint wiring protocol to the flow machine.
- Keep dependencies minimal (stdlib unless clearly justified).

Coordinate System
-----------------
- Files `a`-`i` (left to right from Red's perspective), ranks `1`-`10` (bottom to top from Red's perspective).
- Coordinate string: `<file><rank>` (e.g., `e1`, `a10`). Lowercase files; ranks as integers.
- Piece IDs: same-type pieces are distinguished by a 1-based `id` (e.g., Red Soldiers `1`-`5`).

State Machine
-------------
- States: `idle`, `setup`, `play`, `recall`, `end`; any -> `interrupt` on exception.
- `set` can be issued in any state (including during `play`); it abandons the current game and starts `setup`.
- `setup`: handles `set`, allocates `gameID`, initializes board, creates history record, then transitions to `play`.
- `play`: enforces turn order, accepts `move`/`turn` (take-back), emits updated boards, checks end conditions.
- `recall`: loads existing game and allows navigation (`turn`) without changing history; read-only.
- `end`: finished game; can accept `set`/`recall` to start another.
- `interrupt`: emitted on error; stays in current state unless the error is fatal.

JSON Protocol
-------------
- Messages carry a `type` or `command` discriminator; no protocol version field.
- Input commands (stdin or pipe):
  - `set`: `{ "command":"set", "interactionPipe":["blackPipe","redPipe"]|[], "boardID":"HashID|0", "allowTurnBack":true|false }`
    - `boardID` `0` = new game; otherwise must exist in history.
  - `recall`: `{ "command":"recall", "gameID":"HashID" }`
  - `move`: `{ "command":"move", "gameID":"HashID", "from":"e2", "to":"e3" }`
  - `turn`: `{ "command":"turn", "gameID":"HashID", "delta":int }` (positive forward, negative backward; in play only allow odd deltas that keep side-to-move consistent).
  - `display`: `{ "command":"display", "gameID":"HashID" }`
  - `resign`: `{ "command":"resign", "gameID":"HashID" }`
  - `draw_offer`: `{ "command":"draw_offer", "gameID":"HashID" }`
- Output events:
  - `gameID`: `{ "type":"gameID", "gameID":"HashID", "mode":"play|recall" }`
  - `board`: `{ "type":"board", "gameID":"HashID", "boardID":"HashID", "mode":"play|recall|red_win|black_win|draw", "sideToMove":"red|black", "turn":int, "pieces":[{"piece":"general","group":"red","id":1,"coord":"e1"}, ...], "legalMoves": [ {"from":"e2","to":"e3"} ], "message": "optional status text" }`
    - `legalMoves` may be omitted for performance.
  - `exception`: `{ "type":"exception", "gameID":"HashID", "context":"string", "mode":"interrupt" }`
  - `info`: `{ "type":"info", "gameID":"HashID", "message":"string" }`
- Routing: responses go to the same channel as the request (stdin->stdout; pipe->pipe).

Rules and Validation
--------------------
- Piece legality: implemented per piece type; must reject moves leaving own general in check.
- Check/checkmate detection: after each legal move, determine if opposing side has any legal replies; if none and in check -> win, if none and not in check -> draw/stalemate.
- Repetition/draws: track positions; apply Xiangqi repetition rules (threefold/fivefold) as policy; at minimum, detect perpetual check and allow draw.
- Turn order: enforce `sideToMove`; `allowTurnBack` controls whether `turn` commands can go backward during play.
- Victory: capturing the opposing general or checkmate; resign; accepted draw.
- Input validation: reject malformed JSON, unknown commands, out-of-turn moves, and out-of-bounds turns with `exception`.

History Storage
---------------
- Location: `History/<gameID>.json`.
- Format:
```json
{
  "gameID": "HashID",
  "allowTurnBack": true,
  "createdAt": "iso8601",
  "initial": { ...board payload... },
  "moves": [
    { "boardID":"HashID", "from":"e2", "to":"e3", "side":"red" }
  ],
  "result": "ongoing|red_win|black_win|draw"
}
```
- Maintain forward/backward navigation by storing every position hash (`boardID`) and the move that produced it.
- Optional rotation/cleanup policy: keep N recent games or max size; not required to start.

Operational Notes
-----------------
- Config: single JSON/YAML file for defaults (paths, logging level, repetition policy); load in `GlobalState`.
- Logging: structured text to stdout/stderr; include `gameID` and `command`.
- Testing: unit tests for piece legality and check detection; integration tests replaying scripted games from JSON.

MVP Cut
-------
- Required to start coding: `set`, `move`, `display`, `turn` (with back only if `allowTurnBack`), `board` output with `sideToMove`/`turn`/`mode`, repetition as simple threefold detection, history writing/reading, basic checkmate detection.
- Defer: `draw_offer`, advanced repetition policy tuning, time controls.
