"""
Ninja Secret🥷 Utility Functions
Handles secret message processing, target resolution, and formatting
"""

import re
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from pyrogram import enums
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, InlineQueryResultArticle, InputTextMessageContent
from strings import get_string
from strings.font import safe_mbold
from NinjaSecret.utils.whisper_card import whisper_card, modifiers_from_settings

# Ninja-themed emojis and styling
NINJA_EMOJIS = {
    "ninja": "🥷",
    "shuriken": "⭐",
    "scroll": "📜",
    "thought": "💭",
    "whisper": "🤫",
    "fire": "🔥",
    "timer": "⏰",
    "crown": "👑",
    "heart": "💕",
    "stealth": "🌙",
    "see_no_evil": "🙈",
    "hear_no_evil": "🙉",
    "speak_no_evil": "🙊",
    "lightning": "⚡",
    "eyes": "👀",
    "sparkles": "✨",
    "broadcast": "📢"  # Dual message / public indicator
}

def generate_whisper_id() -> str:
    """Generate unique whisper message ID"""
    return str(uuid.uuid4())


def char_length(s: str) -> int:
    """Calculate the character length as counted by Telegram.
    
    Telegram uses UTF-16-LE encoding for character counting in callback alerts.
    This function correctly counts characters including emojis and special unicode.
    
    Args:
        s: The string to measure
        
    Returns:
        The character length as Telegram would count it
    """
    return len(s.encode("utf-16-le")) // 2


# Telegram callback answer text limit
TELEGRAM_CALLBACK_LIMIT = 200

# Maximum timer suffix format: "\n⏰ 999d 23h left"
# Calculated using char_length() = 16 UTF-16 units
MAX_TIMER_SUFFIX = "\n⏰ 999d 23h left"


def get_max_whisper_content_length(modifiers: Dict = None) -> int:
    """Get the maximum allowed content length based on modifiers.
    
    Calculates the available space for content after accounting for
    prefixes and suffixes that will be added based on the modifiers.
    
    Dynamic overhead calculation:
    - Style/burn prefix ("💀 ", "👑 ", "💕 "): 3 UTF-16 units
    - Timer suffix ("\n⏰ 999d 23h left"): 16 UTF-16 units max
    
    Args:
        modifiers: Dictionary of modifiers (style, burn_after_reading, timer, etc.)
        
    Returns:
        Maximum allowed content length in UTF-16 characters
    """
    if modifiers is None:
        modifiers = {}
    
    overhead = 0
    
    # Account for style/burn prefix: emoji (2 UTF-16 units) + space (1 UTF-16 unit) = 3 total
    # Examples: "💀 ", "👑 ", "💕 " - all are 3 UTF-16 units
    if modifiers.get('burn_after_reading') or modifiers.get('style') in ('vip', 'cute'):
        overhead += char_length("💀 ")  # = 3 UTF-16 units
    
    # Account for timer suffix: "\n⏰ {time} left"
    # Maximum format: "999d 23h" (days + hours)
    # Full max suffix: "\n⏰ 999d 23h left" = 16 UTF-16 units
    if modifiers.get('timer'):
        overhead += char_length(MAX_TIMER_SUFFIX)  # = 16 UTF-16 units
    
    # The limit must be strictly less than 200
    return TELEGRAM_CALLBACK_LIMIT - overhead - 1

def get_style_emojis() -> List[str]:
    """Get list of emojis used for different whisper styles
    
    This is used to detect if a title has style indicators.
    Should be kept in sync with the emojis used in create_whisper_inline_result.
    """
    return [
        NINJA_EMOJIS['crown'],      # VIP style
        NINJA_EMOJIS['heart'],      # Cute style
        NINJA_EMOJIS['fire'],       # Burn style
        NINJA_EMOJIS['timer'],      # Timer style
        NINJA_EMOJIS['eyes'],       # Reveal style
        '💀',                        # Burn style alternative
        '🗑️'                         # Delete style
    ]

def get_modifier_type(modifiers: Optional[Dict]) -> str:
    """Determine the type of modifier combination
    
    Returns the primary modifier type based on priority order. When multiple modifiers
    are present (e.g., !burn and !timer), returns the highest priority modifier type.
    
    Priority order (highest to lowest):
        1. VIP style (!vip)
        2. Cute style (!cute)
        3. Burn (!burn, !b) - Both reveal_on_read and burn_after_reading
        4. Delete (!delete, !del, !d) - Only burn_after_reading (silent deletion)
        5. Reveal (!reveal, !r) - Only reveal_on_read (shows who read, no deletion)
        6. Timer (!timer, !t)
        7. Base - Default/no modifiers
    
    Args:
        modifiers: Dictionary of modifier flags. Can be None or empty dict.
    
    Returns:
        String indicating the primary modifier type
    """
    # Defensive check for None modifiers
    if not modifiers:
        return 'base'
    
    if modifiers.get('style') == 'vip':
        return 'vip'
    elif modifiers.get('style') == 'cute':
        return 'cute'
    elif modifiers.get('burn_after_reading') and modifiers.get('reveal_on_read'):
        # !burn or !b - shows who read AND burns (both flags set)
        return 'burn'
    elif modifiers.get('burn_after_reading'):
        # !delete, !del, or !d - silent burn (only burn_after_reading flag)
        return 'delete'
    elif modifiers.get('reveal_on_read'):
        # !reveal or !r - shows who read without burning (only reveal_on_read flag)
        return 'reveal'
    elif modifiers.get('timer'):
        return 'timer'
    else:
        return 'base'

def parse_whisper_command(text: str) -> Tuple[Optional[str], Optional[str], Dict[str, any]]:
    """
    Parse whisper command from inline query
    Format: @ninjasecretbot [message] [targets] [modifiers]
    Dual Message Format: @ninjasecretbot [public_message] [public_targets] | [private_message] [private_targets] [modifiers]

    Returns: (message_content, targets_string, modifiers)
    
    For dual messages, message_content will be a dict with:
      - 'public': public message text
      - 'private': private message text
      - 'public_targets': targets who see the public message
      - 'private_targets': targets who see the private message
    For single messages, message_content will be a string (backward compatible)
    """
    if not text.strip():
        return None, None, {}

    text = re.sub(r'^@\w+\s+', '', text.strip())

    modifiers = {}

    # All modifier patterns use word boundaries to prevent false positives
    # Word boundary pattern: (?<![a-zA-Z0-9])...(?![a-zA-Z0-9])
    # This ensures modifiers like "!reveal" don't match in "!revealme" or "pre!reveal"
    
    # Timer modifier: !timer:N or !t:N (extract first before splitting by pipe)
    TIMER_PATTERN = r'(?<![a-zA-Z0-9])(!timer|!t):(\d+)(?![a-zA-Z0-9])'
    timer_match = re.search(TIMER_PATTERN, text)
    if timer_match:
        modifiers['timer'] = int(timer_match.group(2))
        text = re.sub(TIMER_PATTERN, '', text).strip()
    
    # Reveal-on-read modifier
    # Aliases: !reveal, !r
    # Shows who read the secret without destroying it
    REVEAL_PATTERN = r'(?<![a-zA-Z0-9])(!reveal|!r)(?![a-zA-Z0-9])'
    if re.search(REVEAL_PATTERN, text):
        modifiers['reveal_on_read'] = True
        text = re.sub(REVEAL_PATTERN, '', text).strip()
    
    # Delete/Burn after reading modifier  
    # Aliases: !delete, !del, !d
    # Burns after reading without revealing who read it
    DELETE_PATTERN = r'(?<![a-zA-Z0-9])(!delete|!del|!d)(?![a-zA-Z0-9])'
    if re.search(DELETE_PATTERN, text):
        modifiers['burn_after_reading'] = True
        text = re.sub(DELETE_PATTERN, '', text).strip()
    
    # Burn modifier (reveal + delete combined)
    # Aliases: !burn, !b
    # Shows who read AND burns after reading (maximum security)
    BURN_PATTERN = r'(?<![a-zA-Z0-9])(!burn|!b)(?![a-zA-Z0-9])'
    if re.search(BURN_PATTERN, text):
        modifiers['reveal_on_read'] = True
        modifiers['burn_after_reading'] = True
        text = re.sub(BURN_PATTERN, '', text).strip()

    # VIP style modifier: !vip, !v
    VIP_PATTERN = r'(?<![a-zA-Z0-9])(!vip|!v)(?![a-zA-Z0-9])'
    if re.search(VIP_PATTERN, text):
        modifiers['style'] = 'vip'
        text = re.sub(VIP_PATTERN, '', text).strip()

    # Cute style modifier: !cute, !c, !love, !l
    CUTE_PATTERN = r'(?<![a-zA-Z0-9])(!cute|!love|!c|!l)(?![a-zA-Z0-9])'
    if re.search(CUTE_PATTERN, text):
        modifiers['style'] = 'cute'
        text = re.sub(CUTE_PATTERN, '', text).strip()

    # Check for dual message format (pipe separator)
    # Split by pipe to separate public and private messages
    has_dual_message = '|' in text
    
    if has_dual_message:
        # Split by pipe
        parts = text.split('|', 1)  # Split only on first pipe
        public_part = parts[0].strip()
        private_part = parts[1].strip() if len(parts) > 1 else ""
        
        # Extract targets from the public part
        target_pattern = r'((?:@(?:[\w]+|all|everyone)|[\d]{6,15})(?:\s*,\s*(?:@(?:[\w]+|all|everyone)|[\d]{6,15}))*)\s*$'
        public_target_match = re.search(target_pattern, public_part)
        
        public_targets = None
        public_message = public_part
        
        if public_target_match:
            public_targets = public_target_match.group(1).strip()
            public_message = public_part[:public_target_match.start()].strip()
        else:
            # Try alternative single target pattern
            alt_pattern = r'(@(?:[\w]+|all|everyone)|[\d]{6,15})\s*$'
            alt_match = re.search(alt_pattern, public_part)
            if alt_match:
                public_targets = alt_match.group(1).strip()
                public_message = public_part[:alt_match.start()].strip()
        
        # Extract targets from the private part
        private_target_match = re.search(target_pattern, private_part)
        
        private_targets = None
        private_message = private_part
        
        if private_target_match:
            private_targets = private_target_match.group(1).strip()
            private_message = private_part[:private_target_match.start()].strip()
        else:
            # Try alternative single target pattern
            alt_pattern = r'(@(?:[\w]+|all|everyone)|[\d]{6,15})\s*$'
            alt_match = re.search(alt_pattern, private_part)
            if alt_match:
                private_targets = alt_match.group(1).strip()
                private_message = private_part[:alt_match.start()].strip()
        
        # Must have at least one set of targets
        if not public_targets and not private_targets:
            # No valid targets found in either part
            return text.strip() if text.strip() else None, None, modifiers
        
        # Combine all targets for storage (all authorized users)
        all_targets = []
        if public_targets:
            all_targets.append(public_targets)
        if private_targets:
            all_targets.append(private_targets)
        combined_targets = ','.join(all_targets)
        
        # Return dual message structure
        message_content = {
            'public': public_message if public_message else None,
            'private': private_message if private_message else None,
            'public_targets': public_targets,
            'private_targets': private_targets
        }
        modifiers['dual_message'] = True
        return message_content, combined_targets, modifiers
    
    # Original single message parsing (backward compatible)
    target_pattern = r'((?:@(?:[\w]+|all|everyone)|[\d]{6,15})(?:\s*,\s*(?:@(?:[\w]+|all|everyone)|[\d]{6,15}))*)\s*$'
    target_match = re.search(target_pattern, text)

    if target_match:
        targets_string = target_match.group(1).strip()
        message_content = text[:target_match.start()].strip()
    else:
        alt_pattern = r'(@(?:[\w]+|all|everyone)|[\d]{6,15})\s*$'
        alt_match = re.search(alt_pattern, text)
        if alt_match:
            targets_string = alt_match.group(1).strip()
            message_content = text[:alt_match.start()].strip()
        else:
            return text.strip() if text.strip() else None, None, modifiers

    return message_content if message_content else None, targets_string, modifiers

def format_targets_display(targets: List[Dict], max_display: int = 3) -> str:
    """Format targets for display in messages with clickable mentions"""
    if not targets:
        return "no targets"

    for target in targets:
        if target.get("type") == "all":
            return "everyone"

    target_names = []
    for target in targets[:max_display]:
        display_name = target.get("display_name", target.get("value", "unknown"))

        # Check multiple possible ID fields for clickable mention
        # Priority: resolved_id → target_id → user_id → id
        resolved_id = (
            target.get("resolved_id")
            or target.get("target_id")
            or target.get("user_id")
            or target.get("id")
        )

        # Fallback: username for t.me link when no user ID available
        username = target.get("username")

        # Create clickable mention using user ID if available
        if resolved_id:
            target_names.append(f"[{display_name}](tg://user?id={resolved_id})")
        elif username:
            # Clickable Telegram profile link via username (no user ID needed)
            target_names.append(f"[{display_name}](https://t.me/{username})")
        else:
            target_names.append(display_name)

    if len(targets) > max_display:
        remaining = len(targets) - max_display
        target_names.append(f"and {remaining} more")

    return " & ".join(target_names) if len(target_names) <= 2 else ", ".join(target_names[:-1]) + f" & {target_names[-1]}"

def format_whisper_preview(content: str, max_length: int = 50) -> str:
    """Format whisper content for preview"""
    if len(content) <= max_length:
        return content
    return content[:max_length-3] + "..."

def get_time_remaining_text(expires_at: datetime) -> str:
    """Get human-readable time remaining"""
    if not expires_at:
        return ""

    remaining = expires_at - datetime.utcnow()

    if remaining.total_seconds() <= 0:
        return "expired"

    if remaining.days > 0:
        return f"{remaining.days}d {remaining.seconds // 3600}h"
    elif remaining.seconds >= 3600:
        hours = remaining.seconds // 3600
        minutes = (remaining.seconds % 3600) // 60
        return f"{hours}h {minutes}m"
    elif remaining.seconds >= 60:
        minutes = remaining.seconds // 60
        seconds = remaining.seconds % 60
        return f"{minutes}m {seconds}s"
    else:
        return f"{remaining.seconds}s"

def create_whisper_inline_result(whisper_id: str, content: str, targets: List[Dict], modifiers: Dict, lang: str = "en", expires_at: Optional[datetime] = None) -> Dict:
    """Create inline query result for whisper
    
    The returned dict is a raw Bot API InlineQueryResultArticle whose
    input_message_content carries a Rich Message (`rich_message`). Send it with
    NinjaSecret.utils.rich_api.answer_inline_query(); pyrogram cannot send it.
    The Read button lives inside the rich message, so there is no reply_markup.

    Args:
        content: Can be either a string (single message) or a dict with 'public' and 'private' keys (dual message)
        expires_at: Expiry (naive UTC) shown on timed cards. Must be the same value
            that is stored with the whisper, so the card never disagrees with the database.
    """
    language = get_string(lang)

    target_display = format_targets_display(targets)
    target_count = len([t for t in targets if t.get("type") != "all"]) if not any(t.get("type") == "all" for t in targets) else "∞"

    # Detect if this is a dual message
    is_dual_message = isinstance(content, dict) and 'public' in content and 'private' in content
    
    # Add dual message indicator to style emoji if applicable
    style_emoji = f"{NINJA_EMOJIS['whisper']}{NINJA_EMOJIS['thought']}"
    if is_dual_message:
        style_emoji = f"{NINJA_EMOJIS['broadcast']}{NINJA_EMOJIS['thought']}"  # Public/Private indicator
    
    # Determine modifier type and set appropriate style emoji
    # If dual message, append modifier indicator to preserve both visual cues
    modifier_type = get_modifier_type(modifiers)
    if modifier_type == 'vip':
        modifier_emoji = f"{NINJA_EMOJIS['crown']}{NINJA_EMOJIS['shuriken']}"
    elif modifier_type == 'cute':
        modifier_emoji = f"{NINJA_EMOJIS['ninja']}{NINJA_EMOJIS['heart']}"
    elif modifier_type == 'burn':
        modifier_emoji = f"💀{NINJA_EMOJIS['fire']}"
    elif modifier_type == 'delete':
        modifier_emoji = f"🗑️💥"
    elif modifier_type == 'reveal':
        modifier_emoji = f"{NINJA_EMOJIS['eyes']}{NINJA_EMOJIS['whisper']}"
    elif modifier_type == 'timer':
        modifier_emoji = f"{NINJA_EMOJIS['timer']}{NINJA_EMOJIS['ninja']}"
    else:
        modifier_emoji = None
    
    # If we have both dual message and a modifier, combine them
    # Otherwise use whichever one applies (prioritizing modifier for non-dual messages)
    if is_dual_message and modifier_emoji:
        style_emoji = f"{modifier_emoji}{NINJA_EMOJIS['broadcast']}"  # Modifier + dual indicator
    elif modifier_emoji:
        style_emoji = modifier_emoji

    description_parts = []
    
    # Add dual message indicator in description
    if is_dual_message:
        public_targets_str = content.get('public_targets', '')
        private_targets_str = content.get('private_targets', '')
        if public_targets_str and private_targets_str:
            description_parts.append("Dual message: different targets")
        else:
            description_parts.append("Dual message: targeted")
    
    if target_count == "∞":
        description_parts.append(language["whisper_inline_desc_everyone"])
    else:
        description_parts.append(language["whisper_inline_desc_for"].format(f"{target_display} ({target_count} ᴍᴏɴᴋᴇʏs)"))

    if modifiers.get('burn_after_reading'):
        description_parts.append(language["whisper_inline_desc_burns"])

    if modifiers.get('reveal_on_read'):
        description_parts.append(language["whisper_inline_desc_reveals"])

    if modifiers.get('timer'):
        timer_text = format_timer_display(modifiers['timer'])
        description_parts.append(language["whisper_inline_desc_expires"].format(timer_text))

    description_parts.append(language["whisper_inline_desc_style"].format(modifiers.get('style', 'ᴄʟᴀssɪᴄ').title()))

    is_everyone = any(t.get("type") == "all" for t in targets)
    if is_everyone:
        card_targets = None
    else:
        card_targets = [
            (
                t.get("resolved_id") or t.get("target_id"),
                t.get("display_name") or t.get("username"),
                t.get("username"),
            )
            for t in targets
        ]

    if modifiers.get("timer") and expires_at is None:
        expires_at = datetime.utcnow() + timedelta(seconds=modifiers["timer"])

    rich_message = whisper_card(
        whisper_id,
        card_targets,
        modifiers=modifiers_from_settings(modifiers),
        expires_at=expires_at if modifiers.get("timer") else None,
        read=0,  # a freshly posted card is never read (no eye on single-receiver cards)
    )

    return {
        "type": "article",
        "id": whisper_id,
        "title": language["whisper_inline_title"].format(style_emoji),
        "description": "\n".join(description_parts),
        "input_message_content": {"rich_message": rich_message},
    }

def format_timer_display(seconds: int) -> str:
    """Format timer seconds to human readable"""
    if seconds >= 86400:
        days = seconds // 86400
        return f"{days} day{'s' if days != 1 else ''}"
    elif seconds >= 3600:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        if minutes > 0:
            return f"{hours}h {minutes}m"
        return f"{hours} hour{'s' if hours != 1 else ''}"
    elif seconds >= 60:
        minutes = seconds // 60
        return f"{minutes} minute{'s' if minutes != 1 else ''}"
    else:
        return f"{seconds} second{'s' if seconds != 1 else ''}"

def create_whisper_posted_message(content: str, targets: List[Dict], modifiers: Dict, lang: str = "en") -> str:
    """Create the message that gets posted in chat"""
    target_display = format_targets_display(targets)
    language = get_string(lang)

    # Determine modifier type and set appropriate header
    modifier_type = get_modifier_type(modifiers)
    if modifier_type == 'vip':
        header = language["whisper_delivery_vip"]
    elif modifier_type == 'cute':
        header = language["whisper_delivery_cute"]
    elif modifier_type == 'burn':
        header = language["whisper_delivery_burn"]
    elif modifier_type == 'delete':
        header = language["whisper_delivery_delete"]
    elif modifier_type == 'reveal':
        header = language["whisper_delivery_reveal"]
    elif modifier_type == 'timer':
        header = language["whisper_delivery_timer"]
    else:
        header = language["whisper_delivery_base"]

    message_parts = [header, ""]

    if any(t.get("type") == "all" for t in targets):
        message_parts.append(language["whisper_for_everyone"])
    else:
        message_parts.append(language["whisper_for_target"].format(target_display))

    if modifiers.get('timer'):
        timer_text = format_timer_display(modifiers['timer'])
        message_parts.append(language["whisper_expires"].format(timer_text))

    if modifiers.get('burn_after_reading'):
        if any(t.get("type") == "all" for t in targets):
            message_parts.append(language["whisper_burns_all"])
        else:
            target_count = len(targets)
            message_parts.append(language["whisper_burns_count"].format(target_count))

    message_parts.extend([
        language["whisper_encrypted"],
        ""
    ])

    return "\n".join(message_parts)


def create_timer_countdown_message(whisper_data: Dict, lang: str = "en") -> str:
    """Create timer message with current time remaining for inline message update.
    
    This is used by the background task to update timed whisper messages
    with the current countdown, similar to how !reveal edits the message.
    
    Args:
        whisper_data: Whisper document from database containing settings and target info
        lang: Language code
        
    Returns:
        Formatted message string with time remaining, or None if expired
    """
    language = get_string(lang)
    settings = whisper_data.get("settings", {})
    
    # Get time remaining
    expires_at = settings.get("expires_at")
    if not expires_at:
        return None
    
    time_remaining = get_time_remaining_text(expires_at)
    if time_remaining == "expired":
        return None  # Let cleanup task handle expired whispers
    
    # Build message using the same format as create_whisper_posted_message
    header = language["whisper_delivery_timer"]
    
    message_parts = [header, ""]
    
    # Get target display - use target_mentions, then try targets array, then original_token
    target_mentions = whisper_data.get("target_mentions", "")
    original_token = whisper_data.get("original_target_token", "")
    targets = whisper_data.get("targets", [])
    all_targets = whisper_data.get("all_targets", [])
    
    # Check for @all/@everyone whispers
    is_everyone = False
    if isinstance(original_token, str) and original_token.lower() in ["@all", "@everyone"]:
        is_everyone = True
    elif targets and any(t.get("type") == "all" for t in targets):
        is_everyone = True
    
    if is_everyone:
        message_parts.append(language["whisper_for_everyone"])
    else:
        # Prefer precomputed mentions, then reconstruct from targets, then fall back to original token
        if target_mentions:
            target_display = target_mentions
        elif targets:
            # Use the same formatting logic as the initial whisper message
            target_display = format_targets_display(targets)
        elif all_targets:
            # Fallback to all_targets if available
            target_display = ", ".join([
                t[3] if len(t) > 3 else (t[2] if len(t) > 2 else str(t[0]))
                for t in all_targets if t
            ])
        else:
            target_display = original_token
        message_parts.append(language["whisper_for_target"].format(target_display))
    
    # Add time remaining line (the key update)
    message_parts.append(language["whisper_time_left"].format(time_remaining))
    
    # Add burn after reading info if set (to maintain consistency with original message)
    if settings.get("burn_after_reading"):
        if is_everyone:
            message_parts.append(language["whisper_burns_all"])
        else:
            # Count targets for burn message
            target_count = len(targets) if targets else len(all_targets) if all_targets else 1
            message_parts.append(language["whisper_burns_count"].format(target_count))
    
    message_parts.extend([
        language["whisper_encrypted"],
        ""
    ])
    
    return "\n".join(message_parts)


def create_whisper_keyboard(whisper_id: str) -> InlineKeyboardMarkup:
    """Create inline keyboard for whisper message"""
    buttons = [
        [
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['shuriken']} {safe_mbold('Read secret')} {NINJA_EMOJIS['thought']}",
                callback_data=f"whisper_view_{whisper_id}"
            )
        ]
    ]

    return InlineKeyboardMarkup(buttons)

def create_dashboard_keyboard() -> InlineKeyboardMarkup:
    """Create keyboard for user dashboard"""
    buttons = [
        [
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['thought']} {safe_mbold('Send a secret')} {NINJA_EMOJIS['shuriken']}",
                switch_inline_query_current_chat=""
            ),
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['ninja']} {safe_mbold('Quick learn')}",
                callback_data="whisper_tutorial"
            )
        ],
        [
            InlineKeyboardButton(
                f"🎯 {safe_mbold('Recent people')}",
                callback_data="whisper_recent_targets"
            ),
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['shuriken']} {safe_mbold('Secret stats')}",
                callback_data="whisper_stats"
            )
        ],
        [
            InlineKeyboardButton(
                f"⚙️ {safe_mbold('Your settings')} {NINJA_EMOJIS['scroll']}",
                callback_data="whisper_settings"
            ),
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['stealth']} {safe_mbold('Fun styles')}",
                callback_data="whisper_styles"
            )
        ],
        [
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['scroll']} {safe_mbold('Help')}",
                callback_data="whisper_help"
            )
        ]
    ]

    return InlineKeyboardMarkup(buttons)

def create_empty_query_response(lang: str = "en") -> InlineQueryResultArticle:
    """Create response for empty inline query"""
    language = get_string(lang)
    return InlineQueryResultArticle(
        id="empty_query",
        title=language["whisper_empty_title"].format(NINJA_EMOJIS['ninja']),
        description=language["whisper_empty_desc"].format(NINJA_EMOJIS['ninja']),
        input_message_content=InputTextMessageContent(
            message_text=create_empty_query_help_text(lang),
            parse_mode=enums.ParseMode.MARKDOWN
        ),
        reply_markup=create_empty_query_keyboard()
    )

def create_empty_query_help_text(lang: str = "en") -> str:
    """Create help text for empty query"""
    language = get_string(lang)
    return language["whisper_7"]

def create_empty_query_keyboard() -> InlineKeyboardMarkup:
    """Create keyboard for empty query response"""
    buttons = [
        [
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['lightning']} {safe_mbold('Try now')} {NINJA_EMOJIS['thought']}",
                switch_inline_query_current_chat="secret message @username"
            ),
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['ninja']} {safe_mbold('Tutorial')}",
                callback_data="whisper_tutorial"
            )
        ]
    ]

    return InlineKeyboardMarkup(buttons)

def check_user_in_targets(user_id: int, username: Optional[str], targets_string: str) -> bool:
    """Check if a user is in the targets string
    
    Args:
        user_id: Telegram user ID
        username: Telegram username (without @)
        targets_string: Comma-separated targets like "@user1,@user2,123456789"
    
    Returns:
        True if user is in targets, False otherwise
    """
    if not targets_string:
        return False
    
    # Split targets by comma
    target_tokens = [token.strip() for token in targets_string.split(",")]
    
    for token in target_tokens:
        # Check for @all/@everyone
        if token.lower() in ["@all", "@everyone"]:
            return True
        
        # Check username match (case-insensitive)
        if token.startswith("@") and username:
            if token[1:].lower() == username.lower():
                return True
        
        # Check user ID match
        if token.isdigit() and 4 <= len(token) <= 15:
            if int(token) == user_id:
                return True
    
    return False

def get_content_for_user(content: any, user_id: int, username: Optional[str], is_sender: bool, is_owner: bool, is_sudo: bool = False) -> Optional[str]:
    """Get the appropriate content for a user based on dual message logic
    
    Dual Message Logic:
    - The | operator activates dual mode
    - First part (before |): If has targets → for those targets only. If NO targets → PUBLIC
    - Second part (after |): For specified targets only
    - If user is in second part targets → sees second part (takes precedence)
    - If user is in first part targets → sees first part
    - If first part has NO targets AND user not in second part → sees first part (public)
    - Otherwise → no access
    
    Privileged Access:
    - Sender, owner, and sudo users can always see private content for moderation purposes
    
    Args:
        content: Either a string (single message) or dict (dual message)
        user_id: User's Telegram ID
        username: User's Telegram username (without @)
        is_sender: Whether the user is the message sender
        is_owner: Whether the user is the bot owner (OWNER_ID from config)
        is_sudo: Whether the user is a sudo user (member of SUDOERS list managed via /addsudo command).
                 Sudo users have moderation privileges similar to the owner. Defaults to False for backward compatibility.
    
    Returns:
        The appropriate message content, or None if user shouldn't see any message
    """
    # Backward compatibility: single message (string)
    if isinstance(content, str):
        return content
    
    # Dual message: check which part the user should see
    if isinstance(content, dict) and 'public' in content and 'private' in content:
        public_targets = content.get('public_targets', '')
        private_targets = content.get('private_targets', '')
        
        # Sender, owner, and sudo users can always see private content
        if is_sender or is_owner or is_sudo:
            return content.get('private', content.get('public', 'No message'))
        
        # Check if user is in private targets (second part - takes precedence)
        if private_targets and check_user_in_targets(user_id, username, private_targets):
            return content.get('private', 'No message')
        
        # Check if user is in public targets (first part)
        if public_targets and check_user_in_targets(user_id, username, public_targets):
            return content.get('public', 'No message')
        
        # If first part has NO targets (public), show it to unauthorized users
        if not public_targets and content.get('public'):
            return content.get('public', 'No message')
        
        # User not authorized for either part
        return None
    
    # Fallback for unknown format
    return str(content) if content else None

def create_secret_revealed_text(content: str, sender_username: str, whisper_data: Dict) -> str:
    """Create text shown when secret is revealed"""
    burn_info = ""
    timer_info = ""

    if whisper_data.get("settings", {}).get("burn_after_reading"):
        targets = whisper_data.get("targets", [])
        unread_targets = [t for t in targets if not t.get("read_at")]
        if len(unread_targets) > 1:
            burn_info = f"\n💀 Burns when {len(unread_targets)-1} more have read!"
        elif len(unread_targets) == 1:
            burn_info = "\n💀 Burns when 1 more reads!"
        else:
            burn_info = "\n💀 This was the last read - message burned!"

    if whisper_data.get("settings", {}).get("expires_at"):
        time_remaining = get_time_remaining_text(whisper_data["settings"]["expires_at"])
        if time_remaining != "expired":
            timer_info = f"\n{NINJA_EMOJIS['timer']} {time_remaining} left"

    return f'" {content} "{burn_info}{timer_info}\n\n{NINJA_EMOJIS["ninja"]} Just between us, no one else can read this!'

def create_unauthorized_access_text(lang: str = "en") -> str:
    """Create text for unauthorized access attempt"""
    language = get_string(lang)
    return language["whisper_4"]

def create_unauthorized_keyboard() -> InlineKeyboardMarkup:
    """Create keyboard for unauthorized access"""
    buttons = [
        [
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['shuriken']} {safe_mbold('Create a secret')}",
                switch_inline_query_current_chat=""
            )
        ]
    ]

    return InlineKeyboardMarkup(buttons)

def format_user_stats(stats: Dict, lang: str = "en") -> str:
    """Format user statistics for display"""
    achievements_text = ""
    if stats.get("achievements"):
        achievement_names = {
            "secret_swinger": f"🥇 {safe_mbold('Secret Swinger (50+ secrets)')}",
            "burn_master": f"💀 {safe_mbold('Burn Master (10+ vanish-after-read)')}",
            "time_keeper": f"{NINJA_EMOJIS['timer']} {safe_mbold('Time Keeper (5+ timed drops)')}",
            "social_butterfly": f"{NINJA_EMOJIS['stealth']} {safe_mbold('Social Butterfly (20+ group secrets)')}",
            "whisper_rookie": f"{NINJA_EMOJIS['shuriken']} {safe_mbold('First secret (rookie!)')}",
            "banana_collector": f"{NINJA_EMOJIS['shuriken']} {safe_mbold('25+ secrets received')}"
        }

        user_achievements = [achievement_names.get(ach, ach) for ach in stats["achievements"]]
        achievements_text = "\n🏆 **" + safe_mbold("Your achievements") + ":\n" + "\n".join(user_achievements)

    favorite_targets = stats.get("favorite_targets", {})
    top_targets_text = ""
    if favorite_targets:
        sorted_targets = sorted(favorite_targets.items(), key=lambda x: x[1], reverse=True)[:3]
        top_targets_text = f"\n🎯 **{safe_mbold('People you talk to most')}:**\n"
        for i, (target_id, count) in enumerate(sorted_targets, 1):
            top_targets_text += f"{i}. @user{target_id} ({count} secrets exchanged)\n"

    weekly_stats = stats.get("weekly_stats", {})

    language = get_string(lang)
    return language["whisper_5"].format(
        weekly_stats.get('secrets_sent', 0),
        weekly_stats.get('secrets_received', 0),
        stats.get('secrets_burned', 0),
        stats.get('secrets_timed', 0)
    ) + achievements_text + top_targets_text

def create_stats_keyboard(user_id: int) -> InlineKeyboardMarkup:
    """Create keyboard for stats display"""
    buttons = [
        [
            InlineKeyboardButton(
                f"{NINJA_EMOJIS['ninja']} {safe_mbold('Full stats')}",
                callback_data=f"whisper_full_stats_{user_id}"
            ),
            InlineKeyboardButton(
                f"🗑 {safe_mbold('Clean up')} {NINJA_EMOJIS['scroll']}",
                callback_data="whisper_clean_history"
            )
        ],
        [
            InlineKeyboardButton(
                f"🏠 {safe_mbold('Home')} {NINJA_EMOJIS['shuriken']}",
                callback_data="whisper_dashboard"
            )
        ]
    ]

    return InlineKeyboardMarkup(buttons)
