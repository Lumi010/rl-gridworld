"""GridWorld environment with static or dynamic obstacles."""

import random
from collections import deque

from config import GOAL_REWARD, OBSTACLE_HIT_REWARD, WALL_HIT_REWARD


class GridWorld:
    """2D grid environment for a Q-learning agent."""

    def __init__(self, size=10, density=0.2, seed=None, dynamic_obstacles=True):
        self.size = size
        self.density = density
        self.seed = seed
        self.dynamic_obstacles = dynamic_obstacles

        if self.seed is not None:
            random.seed(self.seed)

        self.agent_pos = (0, 0)
        self.initial_obstacles = self._build_valid_obstacle_map()
        self.obstacles = set(self.initial_obstacles)

    def _build_valid_obstacle_map(self):
        max_attempts = 50
        for _ in range(max_attempts):
            obstacles = self._generate_obstacles()
            if self._is_path_valid(obstacles):
                return obstacles
        print("Warning: failed to generate valid map after 50 attempts; using no obstacles.")
        return set()

    def _generate_obstacles(self):
        total_cells = self.size * self.size
        requested = int(self.density * total_cells)
        start = (0, 0)
        goal = (self.size - 1, self.size - 1)
        obstacles = set()

        while len(obstacles) < requested:
            row = random.randint(0, self.size - 1)
            col = random.randint(0, self.size - 1)
            pos = (row, col)
            if pos != start and pos != goal:
                obstacles.add(pos)

        return obstacles

    def _is_path_valid(self, obstacles):
        start = (0, 0)
        goal = (self.size - 1, self.size - 1)
        queue = deque([start])
        visited = {start}

        while queue:
            row, col = queue.popleft()
            if (row, col) == goal:
                return True

            for next_row, next_col in (
                (row - 1, col),
                (row + 1, col),
                (row, col - 1),
                (row, col + 1),
            ):
                next_pos = (next_row, next_col)
                if not (0 <= next_row < self.size and 0 <= next_col < self.size):
                    continue
                if next_pos in obstacles or next_pos in visited:
                    continue
                visited.add(next_pos)
                queue.append(next_pos)

        return False

    def reset(self):
        self.agent_pos = (0, 0)
        self.obstacles = set(self.initial_obstacles)
        return self.get_state()

    def get_state(self):
        row, col = self.agent_pos
        up_blocked = int(self._is_blocked(row - 1, col))
        down_blocked = int(self._is_blocked(row + 1, col))
        left_blocked = int(self._is_blocked(row, col - 1))
        right_blocked = int(self._is_blocked(row, col + 1))

        distance = self.get_distance((row, col))
        up_far = int(self._is_obstacle((row - 2, col)))
        down_far = int(self._is_obstacle((row + 2, col)))
        left_far = int(self._is_obstacle((row, col - 2)))
        right_far = int(self._is_obstacle((row, col + 2)))

        return (
            row,
            col,
            up_blocked,
            down_blocked,
            left_blocked,
            right_blocked,
            distance,
            up_far,
            down_far,
            left_far,
            right_far,
        )

    def render(self):
        for i in range(self.size):
            line = []
            for j in range(self.size):
                if (i, j) == self.agent_pos:
                    line.append("A")
                elif (i, j) == (0, 0):
                    line.append("S")
                elif (i, j) == (self.size - 1, self.size - 1):
                    line.append("G")
                elif (i, j) in self.obstacles:
                    line.append("X")
                else:
                    line.append(".")
            print(" ".join(line))

    def as_text_map(self):
        """Return the current grid as multiline text."""
        rows = []
        for i in range(self.size):
            line = []
            for j in range(self.size):
                if (i, j) == self.agent_pos:
                    line.append("A")
                elif (i, j) == (0, 0):
                    line.append("S")
                elif (i, j) == (self.size - 1, self.size - 1):
                    line.append("G")
                elif (i, j) in self.obstacles:
                    line.append("X")
                else:
                    line.append(".")
            rows.append(" ".join(line))
        return "\n".join(rows)

    def get_distance(self, pos):
        goal = (self.size - 1, self.size - 1)
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

    def _is_obstacle(self, pos):
        row, col = pos
        return 0 <= row < self.size and 0 <= col < self.size and pos in self.obstacles

    def _is_blocked(self, row, col):
        if not (0 <= row < self.size and 0 <= col < self.size):
            return True
        return (row, col) in self.obstacles

    def _update_obstacles(self):
        if not self.dynamic_obstacles:
            return

        new_obstacles = set()
        for row, col in self.obstacles:
            action = random.choice(("up", "down", "left", "right", "stay", "stay", "stay"))
            if action == "up":
                next_pos = (row - 1, col)
            elif action == "down":
                next_pos = (row + 1, col)
            elif action == "left":
                next_pos = (row, col - 1)
            elif action == "right":
                next_pos = (row, col + 1)
            else:
                next_pos = (row, col)

            next_row, next_col = next_pos
            if not (0 <= next_row < self.size and 0 <= next_col < self.size):
                new_obstacles.add((row, col))
                continue
            if next_pos == (0, 0) or next_pos == (self.size - 1, self.size - 1):
                new_obstacles.add((row, col))
                continue
            if next_pos in new_obstacles:
                new_obstacles.add((row, col))
                continue
            new_obstacles.add(next_pos)

        self.obstacles = new_obstacles

    def step(self, action):
        row, col = self.agent_pos
        old_distance = self.get_distance(self.agent_pos)

        if action == "up":
            next_row, next_col = row - 1, col
        elif action == "down":
            next_row, next_col = row + 1, col
        elif action == "left":
            next_row, next_col = row, col - 1
        elif action == "right":
            next_row, next_col = row, col + 1
        else:
            next_row, next_col = row, col

        if not (0 <= next_row < self.size and 0 <= next_col < self.size):
            return self.get_state(), WALL_HIT_REWARD, False
        if (next_row, next_col) in self.obstacles:
            return self.get_state(), OBSTACLE_HIT_REWARD, False

        self.agent_pos = (next_row, next_col)
        new_distance = self.get_distance(self.agent_pos)

        self._update_obstacles()
        if self.agent_pos in self.obstacles:
            return self.get_state(), OBSTACLE_HIT_REWARD, False

        if self.agent_pos == (self.size - 1, self.size - 1):
            return self.get_state(), GOAL_REWARD, True

        if new_distance < old_distance:
            reward = -0.5
        elif new_distance > old_distance:
            reward = -1.5
        else:
            reward = -1.0

        return self.get_state(), reward, False
