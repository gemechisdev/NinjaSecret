"""
Ninja Secret🥷 Start Command Integration
Adds ninja-themed welcome experience to the start command
"""

from pyrogram import filters
from pyrogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup

from NinjaSecret import app
from NinjaSecret.logging import LOGGER
from NinjaSecret.mongo.whisperdb import get_user_whisper_stats
from NinjaSecret.misc import SUDOERS
from NinjaSecret.utils.rich_api import send_rich_message, RichApiError
from NinjaSecret.utils.whisper_card import whisper_card
from NinjaSecret.utils.whisper_utils import (
    create_dashboard_keyboard,
    format_user_stats,
    NINJA_EMOJIS
)
from strings.font import safe_mbold
from config import BANNED_USERS, OWNER_ID

logger = LOGGER(__name__)

# This will be called when user sends /start whisper
@app.on_message(filters.command(["whisper"]) & filters.private & ~BANNED_USERS)
async def whisper_start(client, message: Message):
    """Handle /whisper command for direct whisper dashboard access"""
    try:
        user_id = message.from_user.id
        username = message.from_user.first_name or "Ninja Friend"

        # Get user stats
        stats = await get_user_whisper_stats(user_id)

        # Create welcome message
        ninja_line = f"{NINJA_EMOJIS['ninja']} *" + safe_mbold("The ninja shows up") + "*"
        welcome_text = f"""{ninja_line}

🎉 **Hey there, {username}! I'm Ninja Secret!**

🤫 I'm your personal secret-delivery ninja!
Drop private messages in any chat without anyone knowing.

✨ **What I do:**
🎯 Send secrets to specific people only
💀 Messages that vanish after reading
⏰ Timed secrets that self-destruct
🌙 Multi-target secrets made easy

Ready when you are {NINJA_EMOJIS['scroll']}"""

        # Show stats if user has used the bot before
        if stats.get('secrets_sent', 0) > 0 or stats.get('secrets_received', 0) > 0:
            welcome_text += f"\n\n{format_user_stats(stats, 'en')}"

        # Create keyboard
        keyboard = create_dashboard_keyboard()

        # Send sticker first
        await message.reply_sticker("CAACAgUAAxkBAAEQI1BlTLmx7PtOO3aPNshEU2gCy7iAFgACNQUAApqMuVeA6eJ50VbvmDME")

        # Send main message
        await message.reply_text(
            welcome_text,
            reply_markup=keyboard
        )

    except Exception as e:
        logger.error(f"Whisper start error: {e}")
        await message.reply_text(
            f"{NINJA_EMOJIS['see_no_evil']} Something went wrong! Please try again later."
        )

@app.on_message(filters.command(["richtest"]) & ~BANNED_USERS)
async def rich_message_test(client, message: Message):
    """Owner/sudo only: send sample whisper cards through sendRichMessage.

    Use it after deploying to confirm the Bot API accepts rich messages:
    it sends a single-receiver card (unread, then read) and a two-receiver card.
    """
    user = message.from_user
    if not user or not (user.id == OWNER_ID or user.id in SUDOERS):
        return

    me = (user.id, user.first_name or "You", user.username)
    other = (987654321, "SONAN")
    samples = [
        ("single, unread", whisper_card("richtest", [me])),
        ("single, read (eye)", whisper_card("richtest", [me], read=1)),
        ("two receivers", whisper_card("richtest", [me, other], read=1)),
    ]
    report = []
    for title, card in samples:
        try:
            await send_rich_message(message.chat.id, card)
            report.append(f"✅ {title}")
        except RichApiError as e:
            report.append(f"❌ {title}: {e}")
    await message.reply_text("sendRichMessage test:\n" + "\n".join(report))


def create_whisper_start_keyboard() -> InlineKeyboardMarkup:
    """Create keyboard for whisper start integration"""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['shuriken']} {NINJA_EMOJIS['thought']} {safe_mbold('Send a secret')}",
                switch_inline_query_current_chat=""
            ),
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['ninja']} {safe_mbold('Quick learn')}",
                callback_data="whisper_tutorial"
            )
        ],
        [
            InlineKeyboardButton(
                f"⚙️ {NINJA_EMOJIS['scroll']} {safe_mbold('Your settings')}",
                callback_data="whisper_settings"
            ),
            InlineKeyboardButton(
                f"📊 {NINJA_EMOJIS['shuriken']} {safe_mbold('Secret stats')}",
                callback_data="whisper_stats"
            )
        ],
        [
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['stealth']} {NINJA_EMOJIS['sparkles']} {safe_mbold('Fun styles')}",
                callback_data="whisper_styles"
            ),
            InlineKeyboardButton(
                f"💬 {NINJA_EMOJIS['scroll']} {safe_mbold('Help')}",
                callback_data="whisper_help"
            )
        ]
    ])

# Add whisper button to existing start command
def get_whisper_integration_button() -> InlineKeyboardButton:
    """Get button to add to existing start command"""
    return InlineKeyboardButton(
        f"{NINJA_EMOJIS['ninja']} {NINJA_EMOJIS['whisper']} {safe_mbold('Secrets')}",
        callback_data="whisper_dashboard"
    )
