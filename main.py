def create_grid():
    grid = [
        ['S', '.', '.'],
        ['.', '.', '.'],
        ['.', '.', 'G']
    ]
    return grid


def print_grid(grid):
    for row in grid:
        print(" ".join(row))


def main():
    grid = create_grid()
    print_grid(grid)


if __name__ == "__main__":
    main()