"""Entry point for the RL GridWorld project."""

import argparse
import random

from agent import Agent
from environment import GridWorld
from metrics import summarize_training
from qio import load_q_table, save_q_table
from trainer import evaluate_agent, train_agent


def build_parser():
    parser = argparse.ArgumentParser(description="Train a Q-learning agent in GridWorld.")
    parser.add_argument("--size", type=int, default=10, help="Grid size (NxN).")
    parser.add_argument("--density", type=float, default=0.2, help="Obstacle density [0-1].")
    parser.add_argument("--episodes", type=int, default=300, help="Training episodes.")
    parser.add_argument("--max-steps", type=int, default=80, help="Max steps per episode.")
    parser.add_argument("--log-interval", type=int, default=50, help="Episode interval for progress logs.")
    parser.add_argument("--test-episodes", type=int, default=50, help="Evaluation episodes.")
    parser.add_argument("--seed", type=int, default=None, help="Random seed.")
    parser.add_argument("--alpha", type=float, default=0.02, help="Learning rate.")
    parser.add_argument("--gamma", type=float, default=0.9, help="Discount factor.")
    parser.add_argument("--epsilon", type=float, default=1.0, help="Initial exploration rate.")
    parser.add_argument("--epsilon-decay", type=float, default=0.995, help="Epsilon decay per episode.")
    parser.add_argument("--min-epsilon", type=float, default=0.1, help="Lower bound for epsilon.")
    parser.add_argument(
        "--static-obstacles",
        action="store_true",
        help="Disable obstacle movement during episodes.",
    )
    parser.add_argument(
        "--show-policy",
        action="store_true",
        help="Print best-known policy map at the end of training.",
    )
    parser.add_argument(
        "--show-map",
        action="store_true",
        help="Print environment map before training.",
    )
    parser.add_argument("--save-q", type=str, default="", help="Path to save learned Q-table.")
    parser.add_argument("--load-q", type=str, default="", help="Path to load existing Q-table.")
    return parser


def main():
    args = build_parser().parse_args()
    if args.seed is not None:
        random.seed(args.seed)

    env = GridWorld(
        size=args.size,
        density=args.density,
        seed=args.seed,
        dynamic_obstacles=not args.static_obstacles,
    )
    if args.show_map:
        print("Initial map:")
        print(env.as_text_map())
        print()
    agent = Agent(
        alpha=args.alpha,
        gamma=args.gamma,
        epsilon=args.epsilon,
        decay=args.epsilon_decay,
        min_epsilon=args.min_epsilon,
    )
    if args.load_q:
        agent.q_table = load_q_table(args.load_q)
        print(f"Loaded Q-table from: {args.load_q}")

    print("Starting training...")
    result = train_agent(
        env=env,
        agent=agent,
        episodes=args.episodes,
        max_steps=args.max_steps,
        log_interval=args.log_interval,
    )

    print("Training success rate:", f"{result.success_rate:.2f}")
    summary = summarize_training(result.rewards, result.steps)
    print("Average episode reward:", f"{summary['avg_reward']:.2f}")
    print("Best episode reward:", f"{summary['best_reward']:.2f}")
    print("Average episode steps:", f"{summary['avg_steps']:.2f}")
    print("Starting evaluation...")
    test_rate = evaluate_agent(
        env=env,
        agent=agent,
        episodes=args.test_episodes,
        max_steps=args.max_steps,
    )
    print("Test success rate:", f"{test_rate:.2f}")
    if args.save_q:
        save_q_table(agent.q_table, args.save_q)
        print(f"Saved Q-table to: {args.save_q}")

    if args.show_policy:
        print("\nPolicy map (^ v < >):")
        agent.print_policy_map(args.size)


if __name__ == "__main__":
    main()
