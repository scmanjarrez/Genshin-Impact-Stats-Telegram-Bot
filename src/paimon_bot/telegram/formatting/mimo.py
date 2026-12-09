"""Formatters for the Traveling Mimo run result.

Builds the plain text summary of the finished and claimed tasks.
"""

from paimon_bot.hoyolab.mimo import MimoRunResult


def format_mimo_result(result: MimoRunResult) -> str:
    """Return the summary text of a Traveling Mimo run.

    Args:
        result: Outcome of the Traveling Mimo run.

    Returns:
        The text describing the tasks completed and rewards claimed.
    """
    return (
        f"Traveling Mimo: {result.finished} task(s) completed, "
        f"{result.claimed} reward(s) claimed."
    )
