# GridWorld Reward Lab

Draw a maze. Give two Q-learning agents different rewards. Compare the routes they learn under the same test conditions.

[Open the browser lab](https://lumi010.github.io/rl-gridworld/) · [Classroom experiment](docs/lesson.md)

![GridWorld Reward Lab showing the editor and side-by-side routes](reward-lab.png)

## Try it in class or on your own

1. **Load the example** and predict which agent crosses the yellow hazard tiles.
2. **Train and compare.** Agent A pays 0.2 extra points per hazard visit. Agent B pays 10. Both pay one point per step and gain 18 points at the goal.
3. **Play routes.** With the shipped seed, both agents reach the goal every time. A takes 9 steps and visits 3 hazards. B takes 11 steps and avoids all hazards.
4. **Change one variable and run it again.** Draw your own maze, move the goal, raise the step cost, or introduce sideways slips. Use **Copy experiment link** to send the exact layout, settings, and seed to someone else.

The lab runs training in a browser worker. The shared link contains the setup and recreates the results when opened. It requires no account or upload.

## What is being compared?

| Part | How it works |
|---|---|
| **State and actions** | The agent knows its grid position and chooses an intended move in one of four directions. |
| **Reward** | Every turn costs points. Landing on a hazard adds its cost, and reaching the goal adds 18 points. Walls keep the agent in its current tile. |
| **Learning** | Independent Q-tables start at zero. Each update uses learning rate 0.25 and discount 0.94. Exploration decays toward 6%. A fraction of training episodes start from other clear cells. |
| **Slip** | At the selected rate, a move goes left or right of its intended direction. The two arms use the same evaluation noise streams. |
| **Evaluation** | Greedy evaluation starts at the same marked start on the same maze. Final metrics use 100 seeded trials per policy, with up to 80 turns. The learning curve uses a separate stream of 30 trials per checkpoint. |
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
- `web/app.js` contains the keyboard-accessible maze editor, replay, and chart.
- `test/` checks route outcomes, deterministic comparisons, and share validation.
- The original Python terminal project is available in [legacy/python](legacy/python/README.md).
