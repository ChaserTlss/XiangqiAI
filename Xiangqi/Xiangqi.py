import json
import os
import sys
from typing import List, Dict, Any

base_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(base_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from Xiangqi.Controller.FlowMachine import FlowMachine
from Xiangqi.Controller.GlobalState import GlobalState


def main() -> None:
    history_dir = os.path.join(base_dir, "History")
    state = GlobalState(history_dir=history_dir)
    flow = FlowMachine(state)

    for line in sys.stdin:
        if not line:
            continue
        text = line.strip()
        if not text:
            continue
        try:
            command: Dict[str, Any] = json.loads(text)
        except json.JSONDecodeError:
            _emit([{"type": "exception", "gameID": "", "context": "Invalid JSON", "mode": "interrupt"}])
            continue
        events = flow.process(command)
        _emit(events)


def _emit(events: List[Dict[str, Any]]) -> None:
    for event in events:
        sys.stdout.write(json.dumps(event, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
