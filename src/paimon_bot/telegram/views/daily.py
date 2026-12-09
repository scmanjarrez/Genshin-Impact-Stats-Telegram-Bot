"""Views that claim and show the daily check-in reward.

The check-in is claimed before the reward information is fetched, so the
message always shows the state after the claim. Genshin errors are not
caught here.
"""

from telegram import Update

from paimon_bot.hoyolab.daily import claim_daily_reward, fetch_reward_info
from paimon_bot.telegram import replies
from paimon_bot.telegram.context import CustomContext
from paimon_bot.telegram.formatting.daily import (
    format_checkin_status,
    format_claim_result,
)
from paimon_bot.telegram.identity import chat_id
from paimon_bot.telegram.markup.pages import back_keyboard


async def _checkin_text(context: CustomContext, update: Update) -> str:
    """Claim the daily reward and describe the check-in status.

    Args:
        context: Callback context with the accounts of the bot.
        update: Update of the chat whose account claims the reward.

    Returns:
        The claim result followed by the current check-in status.
    """
    account = context.bot_data.accounts[chat_id(update)]
    result = await claim_daily_reward(account)
    info = await fetch_reward_info(account)
    return format_claim_result(result) + "\n\n" + format_checkin_status(info)


async def show_checkin(update: Update, context: CustomContext) -> None:
    """Claim the daily reward and edit the message with the status.

    Args:
        update: Callback query update whose message is edited.
        context: Callback context with the accounts of the bot.
    """
    await replies.answer(update)
    text = await _checkin_text(context, update)
    await replies.edit(update, text, reply_markup=back_keyboard())


async def send_checkin(update: Update, context: CustomContext) -> None:
    """Claim the daily reward and reply with the status.

    Args:
        update: Update carrying the command message.
        context: Callback context with the accounts of the bot.
    """
    text = await _checkin_text(context, update)
    await replies.send(update, text)
