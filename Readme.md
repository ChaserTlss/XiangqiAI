# Xiangqi AI

This project's purpose is to learn the Machine learning, or more accuracy, about the deep-net AI. Create a simple AI that learning the Xiangqi rule and strategy.

## Components detail
There are three components of it:
 1. Xiangqi component
 2. UI component
 3. AI component

### Xiangqi component

1. It is a python programme
2. It use json as input and output
3. It inside should use a state machine control the flow
4. It should include a group of Xiangqi classes which base on Qi class
5. It can recall and manager the history play

#### Xiangqi Python project

1. Need a way to manager the import libs
2. Use the libraries as less as we can
3. Files Arch:
    1. Component spec.md
    2. Xiangqi.py
    3. Controller
        1. FlowMachine.py
        2. GlobleState.py
    4. Pieces
        1. Piece.py
        2. General.py
        3. Advisor.py
        4. Minister.py
        5. Knights.py
        6. Chariot.py
        7. Cannon.py
        8. Soldier.py
    5. History
        (History data)

#### Xiangqi json format

##### Set (input)

Set is used to start, recall a game. Its sections as following:
```json
{
    "command": "set",
    "interactionPipe":["blackPipeName", "redPipeName"],
    "boardID": "HashID",
    "allowTurnBack": "True/False",
}
```

1. Element number of interactionPipe can be 0 or 2, any other number is illegal with a exception output.
2. If HashID is a 0, initial board as a new game.
3. If HashID is a valid ID in history data, initial board as it.
4. If HashID is not 0 or valid ID, then it is invalid, output a exception.
4. Xiangqi will assign a gameID and output it to each pipe file.
5. Xiangqi will enter play model.
6. Only accept from stdin
7. Before setting finish, it will create a history data file for this play

##### gameID (output)
```json
{
    "type": "gameID",
    "ID": "HashID",
    "model": "play",
}
```
1. Set command will set model as play.
2. Recall command will set model as recall

##### Recall (input)

Recall is used to recall a history play.
```json
{
    "command": "recall",
    "gameID": "HashID",
}
```

1. If gameID is a valid ID in history date, initial board and enter recall model.
2. If gameID is an invalid ID, output a exception.
3. Success, Output gameID to stdout
4. Only accept from stdin

##### Exception (output)

Exception is used to mention other components there is a illegal input or state.

```json
{
    "type": "exception",
    "context": "string, exception result",
    "model": "interrupt",
}
```

1. In most case, exception will interrupt the state
2. If exception come from Illegal Movement, it will keep current model, which allow player move again. (Player can surrender).

##### Turn (input)

```json
{
    "command": "turn",
    "turn": 1234,
}
```

1. Turn can be positive or negative, such 1 means Xiangqi will move to next turn, -3 Xiangqi will back 3 turns.
2. If turn out current gameID's turn bounds, output exception.
3. Only accept Odd Turn number when we are in play model, otherwise output exception. Since take back a move must stay on self's turn.
4. Accept any turn number (not out of bounds) when recall model
5. Output Board (This mean, if input is come from stdin, then output to stdout. if input come from pipe file, then output to pipe file.)

##### Display (input)

Display current board
```json
{
    "command": "display",
}
```

1. Output board

##### Board (output)

```json
{
    "type": "board",
    "pieces": [
        {
            "piece": "general",
            "group": "red",
            "coord": "4J",
        },
        {
            "piece": "cannon",
            "group": "black",
            "coord": "6A",
        },
    ],
    "model": "red win/black win/recall/play",
    "boardID": "HashID",
}
```

##### Move (input)

Move a piece
```json
{
    "command": "move",
    "piece": "piece's current coordinate",
    "next": "piece's next coordinate",
}
```

1. If movement is illegal (Determine by each piece object), return exception.
2. If legal, save this board into history data file, then check victory condition.
3. If victory, output board into each pipe file and end this game (not terrminal program, Xiangqi should wait for next game.)
4. If not one win, output board into each pipe then wait next player move. (Xiangqi should know who can move in this turn.)

#### Xiangqi pieces data struct

##### Piece

1. name (data member)
2. group (data member)
3. ID (data member)
4. initial quantity (static data member)
5. initial position (data member)
6. movement check (abstract function member)

Only ID member need to explain:
ID is used to distinguish identical pieces. Such as there will be five "red soldier", then they are "1, 2, 3, 4, 5". A other example, there will be only one "red general", then it is "1".

#### Xiangqi History data

1. History save as each play, with playId, name is playId.dat
2. Inside each play data file, it is a json format file
3. Its format as follow
```json
{
    "playID": "HashID",
    "initial": {
        "type": "board",
        "pieces": [
            {
                "piece": "general",
                "group": "red",
                "coord": "4J",
            },
            {
                "piece": "cannon",
                "group": "black",
                "coord": "6A",
            },
        ],
        "model": "red win/black win/recall/play",
        "boardID": "HashID",
    },
    "movements": [
        {
            "boardID":"HashID",
            "move": {
                "command": "move",
                "piece": "piece's current coordinate",
                "next": "piece's next coordinate",
            },
        },
        {
            "boardID":"HashID",
            "move": {
                "command": "move",
                "piece": "piece's current coordinate",
                "next": "piece's next coordinate",
            },
        },
    ],
    "result": "Going/red win/black win"
}
```
