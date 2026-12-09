"""Format the Traveler's Diary monthly primogem summary."""

import calendar

from genshin.models import Diary


def format_diary(diary: Diary, month: int) -> str:
    """Format the primogem diary of a month as Telegram HTML.

    Lists the primogems earned during the month and the amount
    obtained from each action category.

    Args:
        diary: Diary returned by the Hoyolab API.
        month: Month number used to label the summary.

    Returns:
        HTML text with the monthly primogem summary.
    """
    header = (
        f"<b>Primogems earned in {calendar.month_name[month]}</b>: "
        f"<code>{diary.data.current_primogems}</code>"
    )
    lines = [
        (
            f"    - {category.name}: "
            f"<code>{category.amount} "
            f"({category.percentage} %)</code>"
        )
        for category in diary.data.categories
    ]
    return "\n".join([header, *lines])
