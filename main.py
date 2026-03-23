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

    if action == "up":
        row -= 1
    elif action == "down":
        row += 1
    elif action == "left":
        col -= 1
    elif action == "right":
        col += 1

    return [row, col]

def main():
    grid = create_grid()
    agent_pos = [0, 0]

    print_grid(grid, agent_pos)
    print("Agent position:", agent_pos)

    action = input("Enter move (up/down/left/right): ")
    agent_pos = move_agent(agent_pos, action)

    print("New position:", agent_pos)


if __name__ == "__main__":
    main()