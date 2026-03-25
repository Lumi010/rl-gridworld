import random
def create_grid():
    grid = [
        ['S', '.', '.'],
        ['.', '.', '.'],
        ['.', '.', 'G']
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
    elif action == "down" and row < 2:
        row += 1
    elif action == "left" and col > 0:
        col -= 1
    elif action == "right" and col < 2:
        col += 1

    return [row, col]
def initialize_q_table():
    Q = {}

    for row in range(3):
        for col in range(3):
            Q[(row, col)] = {
                "up": 0,
                "down": 0,
                "left": 0,
                "right": 0
            }

    return Q
def choose_action(Q, state):
    actions = Q[state]

    # If agent has no knowledge it explores
    if all(value == 0 for value in actions.values()):
        return random.choice(["up", "down", "left", "right"])

    # Otherwise it exploits 
    max_value = max(actions.values())

    best_actions = []
    for action in actions:
        if actions[action] == max_value:
            best_actions.append(action)

    return random.choice(best_actions)
def main():
    Q = initialize_q_table()
    print(Q)
    grid = create_grid()
    agent_pos = [0, 0]

    for episode in range(50):
        print(f"\n=== Episode {episode} ===")
        agent_pos = [0, 0]
        while True:
            print_grid(grid, agent_pos)
            print("Agent position:", agent_pos)
    
            state = tuple(agent_pos)
            action = choose_action(Q, state)

            agent_pos = move_agent(agent_pos, action)

            reward = -1
 
            if agent_pos == [2, 2]:
               reward = 10
               print("🎉 Goal reached! Reward:", reward)
            else:
                print("Reward:", reward)
        
            next_state = tuple(agent_pos)
            max_future = max(Q[next_state].values())

            alpha = 0.1
            gamma = 0.9

            Q[state][action] = Q[state][action] + alpha * (
            reward + gamma * max_future - Q[state][action]
            )
            if agent_pos == [2, 2]:
                break

if __name__ == "__main__":
    main()