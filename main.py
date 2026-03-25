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

def move_agent(agent_pos, action):
    row, col = agent_pos

    if action == "up" and row > 0:
        row -= 1
    elif action == "down" and row < 4:
        row += 1
    elif action == "left" and col > 0:
        col -= 1
    elif action == "right" and col < 4:
        col += 1

    return [row, col]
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
def get_reward(agent_pos):
    if agent_pos == [4, 4]:
        return 10, True   # reward, done
    return -1, False
def step(agent_pos, action):
    new_pos = move_agent(agent_pos, action)
    reward, done = get_reward(new_pos)
    return new_pos, reward, done
def main():
    Q = initialize_q_table()
    episode_steps = []
   
    grid = create_grid()
    agent_pos = [0, 0]
    epsilon = 1.0
    min_epsilon = 0.05
    decay = 0.95
    for episode in range(100):
        print(f"\n=== Episode {episode} ===")
        agent_pos = [0, 0]
        steps = 0
        
        for t in range(50):
            
            print_grid(grid, agent_pos)
            print("Agent position:", agent_pos)
    
            state = tuple(agent_pos)
            action = choose_action(Q, state, epsilon)

            agent_pos, reward, done = step(agent_pos, action)
            steps += 1

            if done:
               print(" Goal reached! Reward:", reward)
            else:
                print("Reward:", reward)
        
            next_state = tuple(agent_pos)
            max_future = max(Q[next_state].values())

            alpha = 0.1
            gamma = 0.9

            Q[state][action] = Q[state][action] + alpha * (
            reward + gamma * max_future - Q[state][action]
            )
            if done:
               break
        print(f"Episode {episode} finished in {steps} steps")
        episode_steps.append(steps)
        epsilon = max(min_epsilon, epsilon * decay)
    print("\nSteps per episode:")
    print(episode_steps)   

if __name__ == "__main__":
    main()