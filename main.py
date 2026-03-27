"""
GridWorld Reinforcement Learning (Q-Learning)

- Custom environment (GridWorld)
- Agent with epsilon-greedy policy
- Q-learning implementation from scratch
# Reward shaping: encourages movement toward goal using distance difference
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

def initialize_q_table(size):
    Q = {}
    for row in range(size):
        for col in range(size):
            Q[(row, col)] = {
                "up": 0,
                "down": 0,
                "left": 0,
                "right": 0
            }
    return Q


# ---------------- ENVIRONMENT ----------------
class GridWorld:
    
    def create_grid(self):
        grid = []

        obstacles = [(1,1), (2,2), (3,1)]  # hardcoded for now

        for i in range(self.size):
            row = []
            for j in range(self.size):

                if (i, j) == (0, 0):
                    row.append('S')

                elif (i, j) == (self.size - 1, self.size - 1):
                    row.append('G')

                elif (i, j) in obstacles:
                    row.append('X')

                else:
                    row.append('.')

            grid.append(row)

        return grid
    
    def get_distance(self, pos):
        goal = (self.size - 1, self.size - 1)
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])
    
    def __init__(self, size=5):
       self.size = size
       self.grid = self.create_grid()
       self.agent_pos = (0, 0)


    def reset(self):
        self.agent_pos = (0, 0)
        return self.agent_pos
    
    def render(self):
        for i, row in enumerate(self.grid):
            for j, cell in enumerate(row):
                if (i, j) == self.agent_pos:
                    print("A", end=" ")
                else:
                    print(cell, end=" ")
            print()  

    def move_agent(self, action):
        row, col = self.agent_pos

        if action == "up" and row > 0:
            row -= 1
        elif action == "down" and row < self.size - 1:
            row += 1
        elif action == "left" and col > 0:
            col -= 1
        elif action == "right" and col < self.size - 1:
            col += 1

        self.agent_pos = (row, col)

    def get_reward(self):
        if self.agent_pos == (self.size - 1, self.size - 1):
            return 10, True
        return -1, False

    def step(self, action):
        old_pos = self.agent_pos
        old_distance = self.get_distance(old_pos)

        row, col = old_pos

    
        if action == "up":
            next_row, next_col = row - 1, col
        elif action == "down":
            next_row, next_col = row + 1, col
        elif action == "left":
            next_row, next_col = row, col - 1
        elif action == "right":
            next_row, next_col = row, col + 1

                # check boundary
        if not (0 <= next_row < self.size and 0 <= next_col < self.size):
            return old_pos, -2, False
            # check obstacle
        if self.grid[next_row][next_col] == 'X':
            return old_pos, -10, False
        new_pos = (next_row, next_col)
        self.agent_pos = new_pos
        
        if new_pos == (self.size - 1, self.size - 1):
            return new_pos, 10, True

        new_distance = self.get_distance(new_pos)
        reward = old_distance - new_distance

        return new_pos, reward, False


# ---------------- AGENT ----------------
class Agent:
    def __init__(self, size):
        self.Q = initialize_q_table(size)
        self.epsilon = 0.6
        self.min_epsilon = 0
        self.decay = 0.96
        self.alpha = 0.1
        self.gamma = 0.9

    def print_policy(self, size):
        arrows = {
            "up": "↑",
            "down": "↓",
            "left": "←",
            "right": "→"
        }

        for row in range(size):
            for col in range(size):
                state = (row, col)

                actions = self.Q[state]
                max_value = max(actions.values())

                best_actions = []
                for action in actions:
                    if actions[action] == max_value:
                        best_actions.append(action)

                best_action = random.choice(best_actions)

                print(arrows[best_action], end=" ")

            print()    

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
    env = GridWorld(size=10)
    agent = Agent(env.size)

    episode_steps = []

    for episode in range(100):
        print(f"\n=== Episode {episode} ===")

        state = env.reset()
        steps = 0

        for t in range(50):

            env.render()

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
    print("\nLearned Policy:")
    agent.print_policy(env.size)


if __name__ == "__main__":
    main()