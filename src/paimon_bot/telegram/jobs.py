"""Names and helpers for the scheduled Telegram jobs.

Jobs are looked up by name so they can be checked and removed later.
The callbacks that run inside the jobs are wired in the notifiers module.
"""

from dataclasses import dataclass
from enum import StrEnum

from telegram.ext import JobQueue

from paimon_bot.telegram.context import CustomContext


class JobKind(StrEnum):
    """Kinds of scheduled job, used as the prefix of the job name."""

    NOTES_REFRESH = "autoupdate_notes"
    RESIN = "resin"
    TEAPOT = "teapot"
    PARAMETRIC = "parametric"
    EXPEDITION = "expedition"
    DAILY_CHECKIN = "daily_checkin"
    MIMO = "mimo"


@dataclass(slots=True, frozen=True)
class NotesTarget:
    """Telegram message that shows the periodically refreshed notes.

    Attributes:
        chat_id: Identifier of the chat holding the message.
        message_id: Identifier of the message to edit.
    """

    chat_id: int
    message_id: int


def job_name(kind: JobKind, chat_id: int) -> str:
    """Build the unique name of a job for a chat.

    Args:
        kind: The kind of job.
        chat_id: Identifier of the chat owning the job. Use 0 for
            global jobs such as the daily check-in.

    Returns:
        The job name in the form '<kind>_<chat_id>'.
    """
    return f"{kind}_{chat_id}"


def has_job(queue: JobQueue[CustomContext], name: str) -> bool:
    """Check whether a job with the given name is scheduled.

    Args:
        queue: The job queue of the application.
        name: The name of the job to look for.

    Returns:
        True if at least one job with that name exists.
    """
    return bool(queue.get_jobs_by_name(name))


def remove_jobs(queue: JobQueue[CustomContext], name: str) -> None:
    """Schedule the removal of every job with the given name.

    Args:
        queue: The job queue of the application.
        name: The name of the jobs to remove.
    """
    for job in queue.get_jobs_by_name(name):
        job.schedule_removal()
