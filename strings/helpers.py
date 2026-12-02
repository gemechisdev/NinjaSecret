"""Help texts for the NinjaSecret bot.

Group-management features (chat control, auth, gban, autopromote, advanced,
utility) have been dropped — this is a whisper/secret-message bot, not a group
manager. Only the help sections that map to features still present are kept.
All text is rendered in the 𝚏𝚘𝚗𝚝 style via strings.font.mbold.
"""
from strings.font import safe_mbold as mbold

# H_B_3 -> broadcast (sudo)
HELP_3 = mbold("""
<b><u>Broadcast</b></u> (sudo users only)

/broadcast [message or reply to a message] — send a message to every chat the bot's in.

<b>Broadcast modes:</b>
<b>-pin</b> — pin the message in the chats
<b>-pinloud</b> — pin it and also notify everyone
<b>-user</b> — send it to people who've started the bot
<b>-assistant</b> — send it from the bot's assistant account
<b>-nobot</b> — skip the bot, only send from the assistant

<b>Example:</b> <code>/broadcast -user -assistant -pin testing broadcast</code>
""")

# H_B_4 -> blacklist (bot-specific)
HELP_4 = mbold("""<b><u>Chat blacklist</b></u> (sudo users only)

Keep certain chats from using the bot.

/blacklistchat [chat ID] — block a chat from using the bot
/whitelistchat [chat ID] — allow a blacklisted chat back in
/blacklistedchat — see all the blacklisted chats
""")

# H_B_5 -> block users (bot access)
HELP_5 = mbold("""
<b><u>Blocked users</b></u> (sudo users only)

Once someone's blocked, the bot just ignores them — they can't use any commands.

/block [username or reply to a user] — block someone from the bot
/unblock [username or reply to a user] — unblock them
/blockedusers — see the list of blocked users
""")

# H_B_8 -> language & settings
HELP_8 = mbold("""<b><u>Language & settings:</b></u>

<b>Language:</b>
/lang or /setlang or /language — change the bot's language

<b>User info:</b>
/id — get the current chat or user ID
/info or /userinfo — look up someone's details
""")

# H_B_9 -> maintenance (ops)
HELP_9 = mbold("""
<b><u>Maintenance mode</b></u> (sudo users only)

/logs — pull up the bot's logs

/logger [enable/disable] — turn logging on or off

/maintenance [enable/disable] — put the bot into (or out of) maintenance mode
""")

# H_B_10 -> ping & stats
HELP_10 = mbold("""
<b><u>Ping & stats:</b></u>

/start — start the bot
/help — open this help menu

/ping — show the bot's ping and system stats

/stats — show the overall stats for the bot
""")

# H_B_11 -> system management
HELP_11 = mbold("""<b><u>System management:</b></u>

<b>System commands (sudo only):</b>
/restart — restart the bot
/getlog or /logs — pull up the bot's logs
/update or /gitpull — update the bot from git

<b>System status:</b>
/cookies — manage cookies
""")

# H_B_12 -> sudo management
HELP_12 = mbold("""<b><u>Sudo management:</b></u>

<b>Sudo commands (owner only):</b>
/addsudo — add a user to the sudo list
/delsudo or /rmsudo — remove a user from the sudo list
/sudolist or /listsudo or /sudoers — see the sudo list
""")

# H_B_13 -> bot info
HELP_13 = mbold("""<b><u>Bot info:</b></u>

<b>Basic commands:</b>
/start — start the bot
/help — open the help menu
/ping or /alive — check if the bot's alive
/stats or /gstats — see the bot's stats
""")

# H_B_14 -> advanced (kept: maintenance + logger + mongo)
HELP_14 = mbold("""<b><u>Advanced features</b></u>

<b>System:</b>
/maintenance — turn maintenance mode on/off (owner only)
/logger — turn logging on/off (sudo only)

<b>Database:</b>
/mongochk — check the MongoDB connection
""")

# H_B_15 -> utility (kept: slowmode cleanup is gone, so just a note)
HELP_15 = mbold("""<b><u>Utility commands:</b></u>

More features on the way...
""")

# Backwards-compat aliases used by the help handler (kept sections only)
HELP_1 = HELP_10   # "hb1"
HELP_2 = HELP_8    # "hb2"
HELP_6 = HELP_9    # "hb6"
HELP_7 = HELP_14   # "hb7"
