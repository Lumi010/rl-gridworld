# RL GridWorld

A Python Q-learning project where an agent learns to navigate a grid from `S` (start) to `G` (goal) while avoiding obstacles.

The project supports both:
- Static obstacles (same map during episode)
- Dynamic obstacles (obstacles can move during episode)

## Why This Project Is Useful

- Demonstrates core reinforcement learning concepts using tabular Q-learning.
- Uses a custom environment and reward shaping logic.
- Includes training and evaluation phases.
- Keeps implementation simple enough for semester viva discussion.

## Project Structure

- `main.py`: CLI entry point and run flow.
- `environment.py`: GridWorld environment, map generation, state and reward logic.
- `agent.py`: Q-table, epsilon-greedy action selection, Bellman update.
- `trainer.py`: training loop and testing loop helpers.
- `config.py`: shared constants for actions and rewards.

## State Representation

Each state includes:
- Agent position: `row`, `col`
- Blocked directions: up/down/left/right (0 or 1)
- Manhattan distance to goal
- Two-step obstacle awareness in four directions

This gives the agent local navigation context instead of using only raw position.

## Reward Design

- Goal reached: `+10`
- Obstacle collision: `-10`
- Wall hit: `-2`
- Move closer to goal: `-0.5`
- Move farther from goal: `-1.5`
- Same distance: `-1.0`

## Run

From project folder:

```bash
python main.py
```

Useful options:

```bash
python main.py --episodes 300 --density 0.2
python main.py --static-obstacles
python main.py --show-policy
python main.py --show-map
python main.py --size 12 --episodes 500 --max-steps 120
python main.py --alpha 0.02 --gamma 0.9 --epsilon 1.0 --epsilon-decay 0.995 --min-epsilon 0.1
python main.py --save-q q_table.json
python main.py --load-q q_table.json --episodes 0 --test-episodes 20
```

PowerShell shortcuts:

```powershell
.\run_train.ps1
.\run_demo.ps1
```

## Sample Output

```text
Starting training...
Episode 50/300
Success rate: 0.28
Avg reward (50 ep): -41.74

Training success rate: 0.46
Starting evaluation...
Test success rate: 0.52
```

## Viva Talking Points

- Why Q-learning is suitable here.
- Why epsilon-greedy exploration is used.
- How Bellman update improves Q-values over episodes.
- Why dynamic obstacles make the task harder.
- How reward shaping improves learning speed.

## Future Work

- Add obstacles with directional velocity instead of random walk.
- Add visualization with matplotlib.
- Save and load Q-table as JSON.
- Compare Q-learning with SARSA or DQN.

## Testing

Optional smoke test (requires pytest):

```bash
python -m pip install pytest
python -m pytest -q test_smoke.py
```
