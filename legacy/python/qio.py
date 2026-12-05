"""Q-table persistence helpers."""

import json


def _state_to_key(state):
    return ",".join(str(value) for value in state)


def _key_to_state(key):
    return tuple(int(value) for value in key.split(","))


def save_q_table(q_table, path):
    serialized = {_state_to_key(state): actions for state, actions in q_table.items()}
    with open(path, "w", encoding="utf-8") as file:
        json.dump(serialized, file, indent=2)


def load_q_table(path):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)
    return {_key_to_state(state_key): actions for state_key, actions in data.items()}
