"""Finish and claim Traveling Mimo tasks for Genshin Impact accounts."""

import logging
from dataclasses import dataclass

import genshin
from genshin.models import MimoTaskStatus, MimoTaskType

from paimon_bot.hoyolab.accounts import GenshinAccount

logger = logging.getLogger(__name__)


@dataclass(slots=True, frozen=True)
class MimoRunResult:
    """Outcome of a Traveling Mimo run.

    Attributes:
        finished: Number of finishable tasks completed during the run.
        claimed: Number of task rewards claimed during the run.
    """

    finished: int
    claimed: int


async def run_mimo(account: GenshinAccount) -> MimoRunResult | None:
    """Finish ongoing Mimo tasks and claim every finished reward.

    Only ongoing tasks of the FINISHABLE type are finished. The task
    list is fetched again after finishing so that the claimed rewards
    reflect the current state. API errors, including an inactive event,
    are logged and reported as None instead of being raised.

    Args:
        account: Genshin account to run the Traveling Mimo tasks for.

    Returns:
        The number of tasks finished and rewards claimed, or None if
        the run failed.
    """
    game = genshin.Game.GENSHIN
    try:
        tasks = await account.client.get_mimo_tasks(game=game)
        to_finish = [
            task
            for task in tasks
            if task.status is MimoTaskStatus.ONGOING
            and task.type == MimoTaskType.FINISHABLE
        ]
        for task in to_finish:
            await account.client.finish_mimo_task(task.id, game=game)
        if to_finish:
            tasks = await account.client.get_mimo_tasks(game=game)
        to_claim = [
            task for task in tasks if task.status is MimoTaskStatus.FINISHED
        ]
        for task in to_claim:
            await account.client.claim_mimo_task_reward(task.id, game=game)
    except genshin.errors.GenshinException as err:
        logger.warning(
            "Traveling Mimo run failed for UID %s: %s",
            account.game_uid,
            type(err).__name__,
        )
        return None
    return MimoRunResult(finished=len(to_finish), claimed=len(to_claim))
