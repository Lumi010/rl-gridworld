"""Utility functions for reporting training metrics."""


def average(values):
    return sum(values) / len(values) if values else 0.0


def summarize_training(rewards, steps):
    """Return compact summary metrics for display."""
    return {
        "episodes": len(rewards),
        "avg_reward": average(rewards),
        "best_reward": max(rewards) if rewards else 0.0,
        "avg_steps": average(steps),
        "best_steps": min(steps) if steps else 0,
    }
