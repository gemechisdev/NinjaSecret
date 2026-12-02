HELP_1 = """<b><u>Chat control commands:</b></u>

<b>Forwarding:</b>
/forward [enable/disable/allow/block] — control who can forward messages in the chat
/forwardstatus — show the current forwarding settings

<b>Links:</b>
/links [enable/disable/allow/block] — control who can share links in the chat
/linksstatus — show the current link settings

<b>Slowmode:</b>
/slowmode [enable/disable] [seconds] — control how fast people can spam
/slowmodestatus — check the slowmode settings
"""

HELP_2 = """
<b><u>Authorized users:</b></u>

Authorized users get to use the bot's admin commands without actually being an admin in the chat.

/auth [username/user_id] — add someone to the authorized list
/unauth [username/user_id] — remove someone from the authorized list
/authusers — show who's currently authorized in this group
"""

HELP_3 = """
<b><u>Broadcast</b></u> (sudo users only)

/broadcast [message or reply to a message] — send a message to every chat the bot's in.

<b>Broadcast modes:</b>
<b>-pin</b> — pin the message in the chats
<b>-pinloud</b> — pin it and also notify everyone
<b>-user</b> — send it to people who've started the bot
<b>-assistant</b> — send it from the bot's assistant account
<b>-nobot</b> — skip the bot, only send from the assistant

<b>Example:</b> <code>/broadcast -user -assistant -pin testing broadcast</code>
"""

HELP_4 = """<b><u>Chat blacklist</b></u> (sudo users only)

Keep certain chats from using the bot.

/blacklistchat [chat ID] — block a chat from using the bot
/whitelistchat [chat ID] — allow a blacklisted chat back in
/blacklistedchat — see all the blacklisted chats
"""

HELP_5 = """
<b><u>Blocked users</b></u> (sudo users only)

Once someone's blocked, the bot just ignores them — they can't use any commands.

/block [username or reply to a user] — block someone from the bot
/unblock [username or reply to a user] — unblock them
/blockedusers — see the list of blocked users
"""

HELP_6 = """<b><u>Autopromote commands:</b></u>

<b>Autopromote:</b>
/autopromote or /apromote — turn on autopromote for a user
/toggleautopromote or /tap — flip autopromote on/off
/autopromotestatus or /aps — check autopromote status

<b>System:</b>
/autoend — start an auto end stream (sudo only)
"""

HELP_7 = """
<b><u>Global ban</b></u> (sudo users only)

/gban [username or reply to a user] — ban someone from every chat the bot's in and block them from the bot
/ungban [username or reply to a user] — unban a globally banned user
/gbannedusers — see who's currently globally banned
"""

HELP_8 = """<b><u>Language & settings:</b></u>

<b>Language:</b>
/lang or /setlang or /language — change the bot's language

<b>User info:</b>
/id — get the current chat or user ID
/info or /userinfo — look up someone's details
"""

HELP_9 = """
<b><u>Maintenance mode</b></u> (sudo users only)

/logs — pull up the bot's logs

/logger [enable/disable] — turn logging on or off

/maintenance [enable/disable] — put the bot into (or out of) maintenance mode
"""

HELP_10 = """
<b><u>Ping & stats:</b></u>

/start — start the bot
/help — open this help menu

/ping — show the bot's ping and system stats

/stats — show the overall stats for the bot
"""

HELP_11 = """<b><u>System management:</b></u>

<b>System commands (sudo only):</b>
/restart — restart the bot
/getlog or /logs — pull up the bot's logs
/update or /gitpull — update the bot from git

<b>System status:</b>
/cookies — manage cookies
"""

HELP_12 = """<b><u>Sudo management:</b></u>

<b>Sudo commands (owner only):</b>
/addsudo — add a user to the sudo list
/delsudo or /rmsudo — remove a user from the sudo list
/sudolist or /listsudo or /sudoers — see the sudo list
"""

HELP_13 = """<b><u>Bot info:</b></u>

<b>Basic commands:</b>
/start — start the bot
/help — open the help menu
/ping or /alive — check if the bot's alive
/stats or /gstats — see the bot's stats
"""

HELP_14 = """<b><u>Advanced features</b></u>

<b>System:</b>
/maintenance — turn maintenance mode on/off (owner only)
/logger — turn logging on/off (sudo only)

<b>Database:</b>
/mongochk — check the MongoDB connection
"""

HELP_15 = """<b><u>Utility commands:</b></u>

<b>Database cleanup:</b>
/cleanup_slowmode — wipe old slowmode entries (owner only)

<b>More:</b>
more features on the way...
"""
