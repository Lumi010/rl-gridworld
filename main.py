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


def choose_action(Q, state, epsilon):

    # Explore
    if random.random() < epsilon:
        return random.choice(["up", "down", "left", "right"])

    # Exploit
    actions = Q[state]
    max_value = max(actions.values())

    best_actions = []
    for action in actions:
        if actions[action] == max_value:
            best_actions.append(action)

    return random.choice(best_actions)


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


# ---------------- MAIN TRAINING ----------------
def main():
    Q = initialize_q_table()
    episode_steps = []

    env = GridWorld()

    epsilon = 1.0
    min_epsilon = 0.01
    decay = 0.98

    alpha = 0.1
    gamma = 0.9

    for episode in range(500):
        print(f"\n=== Episode {episode} ===")

        state = env.reset()
        steps = 0

        for t in range(50):

            print_grid(env.grid, env.agent_pos)
            print("Agent position:", env.agent_pos)

            action = choose_action(Q, state, epsilon)

            next_state, reward, done = env.step(action)
            steps += 1

            if done:
                print("Goal reached! Reward:", reward)
            else:
                print("Reward:", reward)

            max_future = max(Q[next_state].values())

            Q[state][action] = Q[state][action] + alpha * (
                reward + gamma * max_future - Q[state][action]
            )

            state = next_state  # IMPORTANT

            if done:
                break

        print(f"Episode {episode} finished in {steps} steps")
        episode_steps.append(steps)

        epsilon = max(min_epsilon, epsilon * decay)

    print("\nSteps per episode:")
    print(episode_steps)


if __name__ == "__main__":
    main()