# GridWorld Reward Lab

Draw a maze. Give two Q-learning agents different rewards. Compare the routes they learn under the same test conditions.

I started with a maze in Python to learn reinforcement learning. In the browser version, you can see whether a bigger penalty makes an agent take a longer route. Draw your own maze, compare two agents, and share the setup. Open **How it learns** for a short RL introduction and a worked Q-value update.

[Open the browser lab](https://lumi010.github.io/rl-gridworld/) · [Original Python code](legacy/python) · [Classroom experiment](docs/lesson.md)

![GridWorld Reward Lab showing the editor and side-by-side routes](reward-lab.png)

## Try it in class or on your own

1. **Load the example** and predict which agent crosses the yellow hazard tiles.
2. **Train and compare.** Agent A pays 0.2 extra points per hazard visit. Agent B pays 10. Both pay one point per step and gain 18 points at the goal.
3. **Play routes.** With the shipped seed, both agents reach the goal every time. A takes 9 steps and visits 3 hazards. B takes 11 steps and avoids all hazards.
4. **Change one variable and run it again.** Draw your own maze, move the goal, raise the step cost, or introduce sideways slips. Use **Copy experiment link** to send the exact layout, settings, and seed to someone else.

The lab runs training in a browser worker. The shared link contains the setup and recreates the results when opened. It requires no account or upload.

## Tune an experiment

Open **Advanced settings** to change either agent's learning rate, discount, exploration, or random training starts. The goal bonus, step limit, number of final tests, and training and test slip are shared. Leave test slip blank to evaluate with the same slip as training, or enter a value to test a different level of noise on the same maze.

Try **Copy Agent A to Agent B**, then set Agent B's learning rate to zero and run the comparison again. Both agents see the same rewards. A updates its Q-table and B keeps its initial values. The results show what that difference does on this maze. For a second experiment, restore B's learning rate and change only its discount. The comparison records the settings used, and the share link keeps the advanced controls.

Exploration starts with the entered setting as the top of a quadratic decay and stays at or above the floor. Set the two values equal to use a constant chance of random action. Random starts apply only during training. Every test starts at the marked start.

### Repeat and read the graphs

Set **Training seeds** to 3 or 5 to train each agent from scratch several times. With a starting seed of 135 and three repetitions, both agents use 135, 136, and 137. Every trained policy gets the same final test streams, so the seed comparison can show differences from training. The replays use the first seed and the scores pool all test runs.

Open **Learning curve and test method** to plot goal rate, steps per success, hazard visits, or blocked moves at training checkpoints. A gap in steps means there were no successes for that point. The final goals by seed show whether an apparent difference held across the repetitions. Results describe the maze and settings you used.

## What is being compared?

| Part | How it works |
|---|---|
| **State and actions** | The agent knows its grid position and chooses an intended move in one of four directions. |
| **Reward** | Every turn costs points. Landing on a hazard adds its cost, and reaching the goal adds the chosen bonus, 18 by default. Walls keep the agent in its current tile. |
| **Learning** | Independent Q-tables start at zero. The default learning rate is 0.25 and the default discount is 0.94. Exploration decays toward 6%. |
| **Slip** | At the selected rate, a move goes left or right of its intended direction. The two arms share the same evaluation noise streams. |
| **Evaluation** | Greedy evaluation starts at the same marked start on the same maze. The default final test uses 100 seeded trials per policy, with up to 80 turns per trial. The learning curve uses a separate stream of 30 trials per checkpoint. |
| **Metrics** | Goal count, average steps among successful trials, and average hazard visits across all trials. The animated path is one example rollout. |

With zero slip, a trained policy usually gives the same answer on repeated evaluations. The 100 trials represent repeated simulations on one map. To study generalisation, train and test on different mazes in a larger benchmark. This lab focuses on the effect of reward design in the maze you build.

## Run from source

```sh
node serve.mjs
node --test
```

Use Node.js 20 or later and open [the local lab](http://127.0.0.1:8780/). There is no dependency install or build step. Any static server can serve `web/`; use HTTP to enable browser modules and workers.

- `web/grid.js` contains the environment, learner, seeded evaluation, and share format.
- `web/worker.js` runs experiments away from the UI thread.
- `web/app.js` contains the keyboard-accessible maze editor, replay, and results controls.
- `web/charts.js` draws the checkpoint graphs from the worker results.
- `test/` checks route outcomes, deterministic comparisons, and share validation.
- The original Python terminal project is available in [legacy/python](legacy/python/README.md).
