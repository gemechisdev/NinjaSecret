"""Generate the new en.yml:
 - drop group-management strings
 - rewrite kept strings with concise copy
 - apply the mbold 𝚏𝚘𝚗𝚝 font
 - keep whisper_* keys byte-identical (appended verbatim)
Run: PYTHONPATH=. python3 scripts/gen_strings.py
"""
import re, io, sys
import yaml
sys.path.insert(0, "strings")
from strings.font import mbold, safe_mbold

SRC = "strings/langs/en.yml"

DROP_PREFIX = ("chat_control_", "auth_", "gban_", "action_")
DROP_EXACT = {
    "server_4", "server_5", "server_10",
    "setting_5", "setting_14", "setting_15", "setting_16",
    "setting_17", "setting_18", "setting_19",
    "H_B_1", "H_B_2", "H_B_6", "H_B_7",
    "BACK_PAGE", "NEXT_PAGE",
}

COPY = {
    "general_1": "» Reply to a user, or drop a username / user ID.",
    "general_2": "» Something went wrong with that request. Try again.",
    "general_3": "You're an anonymous admin in this chat. Switch back to a user account to use me.",
    "general_4": "» You can't manage this chat.\n\nReload the admin cache with /reload",
    "start_1": "🥷 **Hey {0}!** Welcome to the ninja dojo!\n\n⏰ **Uptime:** {1}\n\n🤫 I'm **Ninja Secret** — send private messages anywhere, zero drama.\n\n✨ **What I do:**\n🎯 Secret messages to specific people\n💀 Messages that vanish after they're read\n⏰ Self-destructing secrets\n\n⭐ **Ready to send one?**",
    "start_2": "🎉 **Hey {0}! I'm Ninja Secret!**\n\n🤫 Your friendly secret message ninja!\n\n✨ **What I can do:**\n🎯 Send secrets to anyone\n💀 Make messages vanish\n⏰ Set timers on secrets\n\nWant to try? 📜",
    "start_3": "🥷 **Welcome to the ninja dojo!**\n\nHey {0}, thanks for adding me to **{1}**.\n\nI'm **{2}**, your whisper ninja! 🤫\n\n💭 **Quick try:**\n`@{2} pizza party! @alice,@bob`\n\n⭐ **Let's go!**",
    "start_4": "» {0} is up and running, all good.",
    "start_5": "» Something went wrong while starting the bot.",
    "help_1": "Tap the buttons below for more info. If something's broken, ask in our support chat.\n\nAll commands can be used with :",
    "help_2": "Message me privately if you need a hand.",
    "ping_1": "Pinging...",
    "ping_2": "🏓 **Pong!**\n\n<b>Ping:</b> <code>{0}ms</code>\n<b>Bot:</b> {1}\n<b>Uptime:</b> <code>{2}</code>\n<b>RAM:</b> <code>{3}</code>\n<b>CPU:</b> <code>{4}</code>\n<b>Disk:</b> <code>{5}</code>\n<b>PyTGCalls:</b> <code>{6}</code>",
    "gstats_1": "Pulling global stats, hang tight...",
    "gstats_2": "No stats yet — chat with {0} first, then check back.",
    "gstats_3": "<u>**Global stats for {0}:”**</u>\n\n🙋‍♀️ **Users:** {1}\n👥 **Chats:** {2}\n💬 **Queries:** {3}\n\n🔥 **Most active:** {4}\n**Count:** {5}\n\n💾 **Top user:** {6}",
    "setting_1": "⚙️ **Bot settings**\n\n🖇**Group:** {0}\n🔖**Group ID:** `{1}`\n💭**Language:** {2}\n\n✅ **Auth users:** {3}\n👮‍♀️ **Admins only:** {4}\n👨‍⚖️ **Admin command:** {5}",
    "BACK_BUTTON": "⬅ Back",
    "CLOSE_BUTTON": "✯ Close ✯",
    "CLOSEMENU_BUTTON": "🗑 Close menu",
    "SUPPORT_BUTTON": "Support",
    "STATS_BUTTON": "📊 Stats",
    "SETTINGS_BUTTON": "⚙ Settings",
    "LANGUAGE_BUTTON": "🌐 Language",
    "SA_B_1": "📊 All stats",
    "SA_B_2": "🤖 Bot stats",
    "SA_B_3": "📈 All stats",
    "error_2": "» Try again in a bit.",
    "error_3": "» Didn't find that command.",
    "block_5": "» No blocked users found.",
    "block_6": "» Getting the blocked list...",
    "block_7": "<b>😫 Blocked users:</b>\n\n",
    "broad_1": "» Starting the broadcast...",
    "broad_2": "<b>Example:</b>\n\n/broadcast [message or reply to a message]",
    "broad_3": "» Broadcast to {0} chats, with {1} pins from the bot.",
    "broad_4": "» Broadcast to {0} users.",
    "broad_8": "» Give me some text to broadcast first.",
    "log_1": "<b>Example:</b>\n/logger [enable | disable]",
    "log_2": "Logging's on.",
    "log_3": "Logging's off.",
    "maint_1": "<b>Example:</b>\n/maintenance [enable | disable]",
    "maint_2": "» Turned {0} maintenance mode on.",
    "maint_3": "» Turned {0} maintenance mode off.",
    "maint_4": "» Maintenance mode is already on.",
    "maint_5": "» Maintenance mode is already off.",
    "black_1": "<b>Example:</b>\n\n/blacklistchat [chat ID]",
    "black_2": "» That chat is already blacklisted.",
    "black_3": "» Added to the blacklist.",
    "black_4": "<b>Example:</b>\n\n/whitelistchat [chat ID]",
    "black_5": "» That chat isn't blacklisted.",
    "black_6": "» Removed from the blacklist.",
    "black_7": "» Blacklisted chats:\n\n",
    "black_8": "» No blacklisted chats on {0}.",
    "black_9": "» Something went wrong.",
    "server_1": "» Couldn't pull the logs.",
    "server_6": "» The bot is already up to date.",
    "server_7": "» Bot updated! Give it a few minutes to restart and pick up the changes.",
    "server_8": "{0} is restarting...\n\nYou can start using it again in about 15-20 seconds.",
    "server_9": "Something went wrong, check the logs.",
    "mongo_1": "MongoDB URL checks out and the connection is good ✅",
    "mongo_2": "Couldn't connect to MongoDB: {0}",
    "mongo_3": "That MongoDB URL doesn't look right 💔",
    "info_1": "» Getting user info...",
    "info_2": "**User info**\n\n**Name:** {0}\n**Username:** {1}\n**User ID:** `{2}`\n**Mention:** {3}",
    "S_B_1": "🥀 Add me 🥀",
    "S_B_2": "🥀 Support 🥀",
    "S_B_3": "➕ Add me to your group ➕",
    "S_B_4": "🥀 Help & commands 🥀",
    "S_B_5": "🥀 Owner 🥀",
    "S_B_6": "🥀 Channel 🥀",
    "S_B_7": "🥀 Source 🥀",
    "S_B_8": "🥀 YouTube 🥀",
    "S_B_9": "🥀 Support 🥀",
    "sudo_1": "» {0} is already on the sudo list.",
    "sudo_2": "» Added {0} to the sudo list.",
    "sudo_3": "» {0} isn't on the sudo list.",
    "sudo_4": "» Removed {0} from the sudo list.",
    "sudo_5": "<u><b>🥀 Owner:</b></u>\n",
    "sudo_6": "\n<u><b>✨ Sudo users:</b></u>\n",
    "sudo_7": "» No sudo users found.",
    "sudo_8": "Failed.",
    "H_B_3": "broadcast",
    "H_B_4": "bl-chat",
    "H_B_5": "bl-user",
    "H_B_8": "lang & settings",
    "H_B_9": "maintenance",
    "H_B_10": "ping",
    "H_B_11": "system mgmt",
    "H_B_12": "sudo mgmt",
    "H_B_13": "bot info",
    "H_B_14": "advanced",
    "H_B_15": "utility",
}


def main():
    raw = open(SRC, encoding="utf8").read()
    old = yaml.safe_load(io.StringIO(raw))

    kept = {}
    for k in old:
        if k.startswith("whisper_"):
            continue
        if k.startswith(DROP_PREFIX) or k in DROP_EXACT:
            continue
        kept[k] = old[k]

    order = [
        "name",
        "general_1", "general_2", "general_3", "general_4",
        "start_1", "start_2", "start_3", "start_4", "start_5",
        "help_1", "help_2",
        "ping_1", "ping_2",
        "gstats_1", "gstats_2", "gstats_3",
        "setting_1",
        "BACK_BUTTON", "CLOSE_BUTTON", "CLOSEMENU_BUTTON", "SUPPORT_BUTTON",
        "STATS_BUTTON", "SETTINGS_BUTTON", "LANGUAGE_BUTTON",
        "SA_B_1", "SA_B_2", "SA_B_3",
        "error_1", "error_2", "error_3",
        "block_5", "block_6", "block_7",
        "broad_1", "broad_2", "broad_3", "broad_4", "broad_8",
        "log_1", "log_2", "log_3",
        "maint_1", "maint_2", "maint_3", "maint_4", "maint_5",
        "black_1", "black_2", "black_3", "black_4", "black_5",
        "black_6", "black_7", "black_8", "black_9",
        "server_1", "server_6", "server_7", "server_8", "server_9",
        "mongo_1", "mongo_2", "mongo_3",
        "info_1", "info_2",
        "S_B_1", "S_B_2", "S_B_3", "S_B_4", "S_B_5", "S_B_6", "S_B_7", "S_B_8", "S_B_9",
        "sudo_1", "sudo_2", "sudo_3", "sudo_4", "sudo_5", "sudo_6", "sudo_7", "sudo_8",
        "H_B_3", "H_B_4", "H_B_5", "H_B_8", "H_B_9", "H_B_10", "H_B_11", "H_B_12", "H_B_13", "H_B_14", "H_B_15",
    ]

    data = {}
    # name stays plain
    data["name"] = old.get("name", "🇺🇸 English")
    # general_2 was dropped from the source file earlier; mb_plugin_button now
    # uses it, so (re)add it explicitly.
    data["general_2"] = safe_mbold(COPY["general_2"])
    seen = {"general_2"}
    for k in order:
        if k == "name":
            continue
        if k not in kept:
            continue
        seen.add(k)
        base = COPY.get(k, str(kept[k]))
        data[k] = safe_mbold(base)

    # safety: any kept key not in order gets appended
    for k in kept:
        if k not in seen:
            seen.add(k)
            data[k] = safe_mbold(COPY.get(k, str(kept[k])))

    # dump non-whisper with yaml (handles escaping of \n correctly)
    buf = io.StringIO()
    yaml.safe_dump(data, buf, allow_unicode=True, default_flow_style=False, sort_keys=False)

    # append whisper keys verbatim
    whisper_block = extract_whisper_block(raw)

    out = buf.getvalue() + "\n# Whisper Messages (kept verbatim)\n" + whisper_block.rstrip() + "\n"
    open(SRC, "w", encoding="utf8").write(out)

    print(f"Wrote {SRC}: {len(kept)} non-whisper keys kept, {len(whisper_block.splitlines())} whisper lines appended")


def extract_whisper_block(raw: str) -> str:
    lines = raw.split('\n')
    block = []
    for ln in lines:
        if re.match(r'^whisper_[A-Za-z0-9_]+:', ln):
            block.append(ln)
    return '\n'.join(block)


if __name__ == "__main__":
    main()
