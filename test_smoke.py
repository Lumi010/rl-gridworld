"""Basic smoke test for environment-agent interaction."""

from agent import Agent
from environment import GridWorld


def test_single_step():
    env = GridWorld(size=6, density=0.1, seed=7, dynamic_obstacles=False)
    agent = Agent(epsilon=0.0)
    state = env.reset()
    action = agent.choose_action(state)
    next_state, reward, done = env.step(action)

    assert isinstance(next_state, tuple)
    assert isinstance(reward, float)
    assert isinstance(done, bool)
