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

def choose_action():
    actions = ["up", "down", "left", "right"]
    action = random.choice(actions)
    return action
def main():
    grid = create_grid()
    agent_pos = [0, 0]

    while True:
        print_grid(grid, agent_pos)
        print("Agent position:", agent_pos)

        action = choose_action()
        print("Action chosen:", action)


        agent_pos = move_agent(agent_pos, action)

        reward = -1  # penalty for each move

        if agent_pos == [2, 2]:
            reward = 10
            print("🎉 Goal reached! Reward:", reward)
            break
        else:
            print("Reward:", reward)


if __name__ == "__main__":
    main()