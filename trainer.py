"""Training and evaluation helpers for GridWorld RL."""

from dataclasses import dataclass


@dataclass
class TrainingResult:
    success_rate: float
    rewards: list
    steps: list


def train_agent(env, agent, episodes=300, max_steps=80, log_interval=50, render=False):
    success_count = 0
    total_rewards = []
    steps_per_episode = []

    for episode in range(episodes):
        state = env.reset()
        episode_reward = 0.0
        step_count = 0

        for _ in range(max_steps):
            if render:
                env.render()

            action = agent.choose_action(state)
            next_state, reward, done = env.step(action)
            agent.learn(state, action, reward, next_state)

            state = next_state
            episode_reward += reward
            step_count += 1

            if done:
                success_count += 1
                break

        agent.decay_epsilon()
        total_rewards.append(episode_reward)
        steps_per_episode.append(step_count)

        if (episode + 1) % log_interval == 0:
            recent = total_rewards[-log_interval:]
            avg_reward = sum(recent) / len(recent)
            success_rate = success_count / (episode + 1)
            print(f"Episode {episode + 1}/{episodes}")
            print(f"Success rate: {success_rate:.2f}")
            print(f"Avg reward ({log_interval} ep): {avg_reward:.2f}\n")

    return TrainingResult(
        success_rate=success_count / episodes if episodes else 0.0,
        rewards=total_rewards,
        steps=steps_per_episode,
    )


def evaluate_agent(env, agent, episodes=50, max_steps=80):
    previous_epsilon = agent.epsilon
    agent.epsilon = 0.0

    success_count = 0
    for _ in range(episodes):
        state = env.reset()
        for _ in range(max_steps):
            action = agent.choose_action(state)
            state, _, done = env.step(action)
            if done:
                success_count += 1
                break

    agent.epsilon = previous_epsilon
    return success_count / episodes if episodes else 0.0
