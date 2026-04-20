"""Q-learning agent implementation."""

import random

from config import ACTIONS


class Agent:
    """Tabular Q-learning agent with epsilon-greedy exploration."""

    def __init__(self, alpha=0.02, gamma=0.9, epsilon=1.0, decay=0.995, min_epsilon=0.1):
        self.q_table = {}
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.decay = decay
        self.min_epsilon = min_epsilon

    def ensure_state(self, state):
        if state not in self.q_table:
            self.q_table[state] = {action: 0.0 for action in ACTIONS}

    def choose_action(self, state):
        self.ensure_state(state)
        if random.random() < self.epsilon:
            return random.choice(ACTIONS)

        action_values = self.q_table[state]
        max_value = max(action_values.values())
        best_actions = [action for action, value in action_values.items() if value == max_value]
        return random.choice(best_actions)

    def learn(self, state, action, reward, next_state):
        self.ensure_state(state)
        self.ensure_state(next_state)
        max_future = max(self.q_table[next_state].values())
        current = self.q_table[state][action]
        self.q_table[state][action] = current + self.alpha * (
            reward + self.gamma * max_future - current
        )

    def decay_epsilon(self):
        self.epsilon = max(self.min_epsilon, self.epsilon * self.decay)

    def greedy_action_for_position(self, position):
        """Return the best known action for the provided (row, col) position."""
        candidates = [state for state in self.q_table if state[0:2] == position]
        if not candidates:
            return "?"

        best_state = max(candidates, key=lambda state: max(self.q_table[state].values()))
        actions = self.q_table[best_state]
        max_value = max(actions.values())
        best_actions = [action for action, value in actions.items() if value == max_value]
        return random.choice(best_actions)

    def print_policy_map(self, size):
        arrows = {"up": "^", "down": "v", "left": "<", "right": ">"}
        for row in range(size):
            line = []
            for col in range(size):
                action = self.greedy_action_for_position((row, col))
                line.append(arrows.get(action, "?"))
            print(" ".join(line))
