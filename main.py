"""
GridWorld Reinforcement Learning (Q-Learning)

- Custom environment (GridWorld)
- Agent with epsilon-greedy policy
- Q-learning implementation from scratch
"""
import random

def create_grid():
    grid = [
        ['S', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', 'G']
    ]
    return grid


def print_grid(grid, agent_pos):
    for i, row in enumerate(grid):
        for j, cell in enumerate(row):
            if [i, j] == agent_pos:
                print("A", end=" ")
            else:
                print(cell, end=" ")
        print()


def initialize_q_table():
    Q = {}
    for row in range(5):
        for col in range(5):
            Q[(row, col)] = {
                "up": 0,
                "down": 0,
                "left": 0,
                "right": 0
            }
    return Q


# ---------------- ENVIRONMENT ----------------
class GridWorld:
    def __init__(self):
        self.grid = create_grid()
        self.agent_pos = [0, 0]

    def reset(self):
        self.agent_pos = [0, 0]
        return tuple(self.agent_pos)

    def move_agent(self, action):
        row, col = self.agent_pos

        if action == "up" and row > 0:
            row -= 1
        elif action == "down" and row < 4:
            row += 1
        elif action == "left" and col > 0:
            col -= 1
        elif action == "right" and col < 4:
            col += 1

        self.agent_pos = [row, col]

    def get_reward(self):
        if self.agent_pos == [4, 4]:
            return 10, True
        return -1, False

    def step(self, action):
        self.move_agent(action)
        reward, done = self.get_reward()
        return tuple(self.agent_pos), reward, done


# ---------------- AGENT ----------------
class Agent:
    def __init__(self):
        self.Q = initialize_q_table()
        self.epsilon = 1.0
        self.min_epsilon = 0.01
        self.decay = 0.95
        self.alpha = 0.1
        self.gamma = 0.9

    def choose_action(self, state):

        # Explore
        if random.random() < self.epsilon:
            return random.choice(["up", "down", "left", "right"])

        # Exploit
        actions = self.Q[state]
        max_value = max(actions.values())

        best_actions = []
        for action in actions:
            if actions[action] == max_value:
                best_actions.append(action)

        return random.choice(best_actions)

    def learn(self, state, action, reward, next_state):
        max_future = max(self.Q[next_state].values())

        self.Q[state][action] = self.Q[state][action] + self.alpha * (
            reward + self.gamma * max_future - self.Q[state][action]
        )

    def decay_epsilon(self):
        self.epsilon = max(self.min_epsilon, self.epsilon * self.decay)


# ---------------- MAIN ----------------
def main():
    env = GridWorld()
    agent = Agent()

    episode_steps = []

    for episode in range(100):
        print(f"\n=== Episode {episode} ===")

        state = env.reset()
        steps = 0

        for t in range(50):

            print_grid(env.grid, env.agent_pos)
            print("Agent position:", env.agent_pos)

            action = agent.choose_action(state)

            next_state, reward, done = env.step(action)
            steps += 1

            if done:
                print("Goal reached! Reward:", reward)
            else:
                print("Reward:", reward)

            agent.learn(state, action, reward, next_state)

            state = next_state

            if done:
                break

        print(f"Episode {episode} finished in {steps} steps")
        episode_steps.append(steps)

        agent.decay_epsilon()

    print("\nSteps per episode:")
    print(episode_steps)


if __name__ == "__main__":
    main()