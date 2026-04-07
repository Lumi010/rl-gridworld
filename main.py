"""
GridWorld Reinforcement Learning (Q-Learning)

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

        for i in range(self.size):
            row = []
            for j in range(self.size):

                if (i, j) == (0, 0):
                    row.append('S')

                elif (i, j) == (self.size - 1, self.size - 1):
                    row.append('G')

                elif (i, j) in self.obstacles:
                    row.append('X')

                else:
                    row.append('.')

            grid.append(row)

        return grid
    
    
    def is_path_valid(self):

        start = (0, 0)
        goal = (self.size - 1, self.size - 1)

        queue = [start]

        visited = set()
        visited.add(start)

        while queue:

            current = queue.pop(0)  
            row, col = current

            if current == goal:
                return True

            moves = [
                (row - 1, col),  # up
                (row + 1, col),  # down
                (row, col - 1),  # left
                (row, col + 1)   # right
            ]

            for next_row, next_col in moves:

                next_pos = (next_row, next_col)

                if not (0 <= next_row < self.size and 0 <= next_col < self.size):
                    continue

                if next_pos in self.obstacles:
                    continue

                if next_pos in visited:
                    continue

                queue.append(next_pos)
                visited.add(next_pos)

    
        return False
    def get_state(self):
        row, col = self.agent_pos

    # --- UP ---
        next_row, next_col = row - 1, col
        if next_row < 0 or (next_row, next_col) in self.obstacles:
            up_blocked = 1
        else:
            up_blocked = 0

    # --- DOWN ---
        next_row, next_col = row + 1, col
        if next_row >= self.size or (next_row, next_col) in self.obstacles:
            down_blocked = 1
        else:
            down_blocked = 0

    # --- LEFT ---
        next_row, next_col = row, col - 1
        if next_col < 0 or (next_row, next_col) in self.obstacles:
            left_blocked = 1
        else:
            left_blocked = 0

    # --- RIGHT ---
        next_row, next_col = row, col + 1
        if next_col >= self.size or (next_row, next_col) in self.obstacles:
            right_blocked = 1
        else:
            right_blocked = 0

    # --- NEW: Distance to goal ---
        distance = self.get_distance((row, col))
        # --- 2-step obstacle awareness ---
        up_far = 1 if self.is_obstacle((row - 2, col)) else 0
        down_far = 1 if self.is_obstacle((row + 2, col)) else 0
        left_far = 1 if self.is_obstacle((row, col - 2)) else 0
        right_far = 1 if self.is_obstacle((row, col + 2)) else 0

        return (
        row, col,
        up_blocked, down_blocked, left_blocked, right_blocked,
        distance,
        up_far, down_far, left_far, right_far
        )
    
    def generate_obstacles(self, density, seed=None):

    #  Control randomness (for reproducibility)
        if seed is not None:
            random.seed(seed)

    #  Calculate how many obstacles we need
        total_cells = self.size * self.size
        num_obstacles = int(density * total_cells)

    #  Use a set to avoid duplicates
        obstacles = set()

    #  Define start and goal positions
        start = (0, 0)
        goal = (self.size - 1, self.size - 1)

    #  Generate obstacles
        while len(obstacles) < num_obstacles:

            row = random.randint(0, self.size - 1)
            col = random.randint(0, self.size - 1)

            position = (row, col)

        #  Avoid placing on start or goal
            if position != start and position != goal:
                obstacles.add(position)

        return obstacles
    
    def get_distance(self, pos):
        goal = (self.size - 1, self.size - 1)
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])
    def is_obstacle(self, pos):
        r, c = pos
        return (0 <= r < self.size and 
                0 <= c < self.size and 
                pos in self.obstacles)
    
    def __init__(self, size=5, density = 0.15, seed=None):
        self.size = size

        max_attempts = 50

        for _ in range(max_attempts):

            self.obstacles = self.generate_obstacles(density, seed)

            if self.is_path_valid():
                break

        else:
            print("Warning: Could not generate valid grid, using empty obstacles")
            self.obstacles = set()

        self.grid = self.create_grid()
        self.agent_pos = (0, 0)


    def reset(self):
        self.agent_pos = (0, 0)
        return self.get_state()
    
    def render(self):
        for i in range(self.size):
            for j in range(self.size):

                if (i, j) == self.agent_pos:
                    print("A", end=" ")

                elif (i, j) == (0, 0):
                    print("S", end=" ")

                elif (i, j) == (self.size - 1, self.size - 1):
                    print("G", end=" ")

                elif (i, j) in self.obstacles:
                    print("X", end=" ")

                else:
                    print(".", end=" ")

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
    
    def update_obstacles(self):
        new_obstacles = set()

        actions = ["up", "down", "left", "right", "stay", "stay", "stay"]

        for obs in self.obstacles:
            row, col = obs
            action = random.choice(actions)

           # print(f"Obstacle {obs} tries {action}")

        # Compute next position
            if action == "up":
                next_pos = (row - 1, col)
            elif action == "down":
                next_pos = (row + 1, col)
            elif action == "left":
                next_pos = (row, col - 1)
            elif action == "right":
                next_pos = (row, col + 1)
            else:  # stay
                next_pos = (row, col)

            #print(f"   → wants to go {next_pos}")    

            next_row, next_col = next_pos

        # --- VALIDATION ---
        #  Stay in bounds
            if not (0 <= next_row < self.size and 0 <= next_col < self.size):
              #  print(" rejected (out of bounds)")
                new_obstacles.add(obs)
                continue

        #  Don't move into goal
            if next_pos == (self.size - 1, self.size - 1):
             #   print(" rejected (goal)")
                new_obstacles.add(obs)
                continue

        
            if next_pos in new_obstacles:
               # print("  rejected (collision)")
                new_obstacles.add(obs)
                continue

        
           # print("  move accepted")
            new_obstacles.add(next_pos)

    # Apply update (two-phase)
        self.obstacles = new_obstacles

    def step(self, action):
        old_pos = self.agent_pos
        row, col = old_pos
        old_distance = self.get_distance(old_pos)

    # --- Compute intended move ---
        if action == "up":
            next_row, next_col = row - 1, col
        elif action == "down":
            next_row, next_col = row + 1, col
        elif action == "left":
            next_row, next_col = row, col - 1
        elif action == "right":
            next_row, next_col = row, col + 1

    # --- Boundary check ---
        if not (0 <= next_row < self.size and 0 <= next_col < self.size):
            return self.get_state(), -2, False

    # --- Obstacle check ---
        if (next_row, next_col) in self.obstacles:
            return self.get_state(), -10, False

    # --- Apply move ---
        self.agent_pos = (next_row, next_col)
        new_distance = self.get_distance(self.agent_pos)

    # --- Move obstacles AFTER agent moves ---
        self.update_obstacles()

    # --- Check if obstacle hits agent ---
        if self.agent_pos in self.obstacles:
            return self.get_state(), -10, False

    # --- Goal check ---
        if self.agent_pos == (self.size - 1, self.size - 1):
            return self.get_state(), 10, True

    # --- Default step penalty ---
        if new_distance < old_distance:
            reward = -0.5   # moving closer → less penalty
        elif new_distance > old_distance:
            reward = -1.5   # moving away → more penalty
        else:
            reward = -1     # same distance

        return self.get_state(), reward, False


# ---------------- AGENT ----------------
class Agent:
    def __init__(self, size):
        self.Q = {}
        self.epsilon = 1
        self.decay = 0.995
        self.min_epsilon = 0.1
        self.alpha = 0.02
        self.gamma = 0.9

    def ensure_state(self, state):
        if state not in self.Q:
            self.Q[state] = {
                "up": 0,
                "down": 0,
                "left": 0,
                "right": 0
            }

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

    # Ensure state exists
        self.ensure_state(state)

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

    # --- Ensure both states exist FIRST ---
        self.ensure_state(state)
        self.ensure_state(next_state)

    # --- Get best future value ---
        max_future = max(self.Q[next_state].values())

    # --- Q-learning update ---
        self.Q[state][action] = self.Q[state][action] + self.alpha * (
            reward + self.gamma * max_future - self.Q[state][action]
        )

    def decay_epsilon(self):
        self.epsilon = max(self.min_epsilon, self.epsilon * self.decay)


# ---------------- MAIN ----------------
def main():
        
    
    env = GridWorld(size=10, density=0.4)
    agent = Agent(env.size)
    success_count = 0
    total_rewards = []

    episode_steps = []

    for episode in range(300):
        print(f"\n=== Episode {episode} ===")

        state = env.reset()
        steps = 0
        episode_reward = 0


        for t in range(80):

           # env.render()

            action = agent.choose_action(state)

            next_state, reward, done = env.step(action)
            episode_reward += reward
            steps += 1

            if done:
                success_count += 1
                print("Goal reached! Reward:", reward)
            else:
                print("Reward:", reward)

            agent.learn(state, action, reward, next_state)

            state = next_state

            if done:
                break

        
        print(f"Episode {episode} finished in {steps} steps")
        episode_steps.append(steps)
        total_rewards.append(episode_reward)
        if (episode + 1) % 50 == 0:
            success_rate = success_count / (episode + 1)

            recent_rewards = total_rewards[-50:]
            avg_reward = sum(recent_rewards) / len(recent_rewards)

            print("\n--- Progress ---")
            print("Episode:", episode + 1)
            print("Success rate:", success_rate)
            print("Avg reward (last 50):", avg_reward)

        agent.decay_epsilon()
    print("\n=== TESTING PHASE ===")

    agent.epsilon = 0  # disable exploration

    test_success = 0
    test_episodes = 50

    for episode in range(test_episodes):
        state = env.reset()

        for t in range(80):
            action = agent.choose_action(state)
            state, reward, done = env.step(action)

            if done:
                test_success += 1
                break   

    test_rate = test_success / test_episodes
    print("Test Success Rate:", test_rate)

    print("\nSteps per episode:")
    print(episode_steps)
    print("\nLearned Policy:")
   #agent.print_policy(env.size)


if __name__ == "__main__":
    main()