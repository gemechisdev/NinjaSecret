"""Rewrite all whisper_* strings in en.yml to casual 𝚏𝚘𝚗𝚝 copy.
 - kills plant / strike / shuriken / jungle / dojo / monkey / "destroyed" / "secure"
   style wording in favour of plain, friendly language
 - fonted with strings.font.safe_mbold
 - only the keys the code actually references are kept; dead keys dropped
Run: PYTHONPATH=. python3 scripts/gen_whisper.py
"""
import re, io, sys
import yaml
sys.path.insert(0, "strings")
from strings.font import safe_mbold

SRC = "strings/langs/en.yml"

W = {
    # legacy top-level whisper_* keys (start / stats / empty-query)
    "whisper_4": "🙈 Not for you!\n\n🥷 This secret isn't meant for you.\nBut you can send your own!\n\n💭 Type: @ninjasecretbot [your secret] [target]",
    "whisper_5": "⭐ **Your stats**\n\n🥷 **This week:**\n• {0} secrets sent 🎯\n• {1} secrets received 📥\n• {2} messages burned 💀\n• {3} timed secrets ⏰",
    "whisper_7": "🎯 **Ninja sees, ninja delivers!**\n🥷 Type your secret + who gets it\n\n💡 **Examples:**\n• `@ninjasecretbot secret @alice`\n• `@ninjasecretbot news @bob,@charlie`\n• `@ninjasecretbot pizza! @all`\n• `@ninjasecretbot confidential @boss !reveal`\n• `@ninjasecretbot meet at 5pm @friend !t:3600`\n\n✨ **Ready to send one?** 📜",
    "whisper_everyone": "everyone",

    # delivery headers:
    "whisper_delivery_base": "🤫 Secret for you!",
    "whisper_delivery_vip": "👑 VIP secret for you!",
    "whisper_delivery_cute": "💕 A cute secret for you!",
    "whisper_delivery_reveal": "👀 Secret for you — I'll show who read it",
    "whisper_delivery_delete": "🗑️ Self-destructing secret for you!",
    "whisper_delivery_burn": "💀 Secret for you — burns after reading",
    "whisper_delivery_timer": "⏰ Timed secret for you!",
    "whisper_for_target": "💌 For: {0}",
    "whisper_for_everyone": "💌 For: everyone!",
    "whisper_expires": "⏰ Expires: {0}",
    "whisper_time_left": "⏰ Time left: {0}",
    "whisper_burns_all": "💀 Burns when everyone has read it",
    "whisper_burns_count": "💀 Self-destructs when all {0} have read it",
    "whisper_encrypted": "",
    "whisper_inline_title": "{0} secret drop!",
    "whisper_inline_desc_for": "for: {0}",
    "whisper_inline_desc_everyone": "for: everyone",
    "whisper_inline_desc_burns": "burns after everyone reads",
    "whisper_inline_desc_reveals": "shows who read it",
    "whisper_inline_desc_expires": "expires: {0}",
    "whisper_inline_desc_style": "style: {0}",

    # --- empty query / recent targets ---
    "whisper_empty_title": "{0} Secret for you!",
    "whisper_empty_desc": "{0} Type your secret + who gets it\n📝 `@ninjasecretbot secret message @bestie`",

    # --- error / validation messages ---
    "whisper_error_viewing": "🙈 Couldn't load this secret. Please try again!",
    "whisper_error_targets": "🙈 Couldn't get target info!",
    "whisper_error_dashboard": "🙈 Couldn't load your dashboard!",
    "whisper_error_stats": "🙈 Couldn't load your stats!",
    "whisper_error_tutorial": "🙈 Couldn't load the tutorial!",
    "whisper_error_styles": "🙈 Couldn't load the styles!",
    "whisper_error_help": "🙈 Couldn't load help!",
    "whisper_error_settings": "🙈 Couldn't load your settings!",

    "whisper_expired_burned": "🙈 This secret is no longer available!",
    "whisper_timer_expired": "⏰ Time's up! This secret has expired!",
    "whisper_burned_after_read": "🔥 This secret burned itself after reading!",

    "whisper_target_info": "👀 Who this secret is for",
    "whisper_targets_label": "🎯 For: {0}",
    "whisper_read_status": "📖 {0} of {1} have read it",
    "whisper_burns_all_read": "💀 Burns once everyone has read it",
    "whisper_expires_in": "⏰ Expires in: {0}",
    "whisper_ninja_secured": "🔒 Locked in — only you & the target can open it",

    # --- stats / dashboard ---
    "whisper_detailed_analytics": "📊 Detailed stats:",
    "whisper_total_sent": "• Secrets sent: {0}",
    "whisper_total_received": "• Secrets received: {0}",
    "whisper_burn_used": "• Burn-after-read used: {0}",
    "whisper_timed_sent": "• Timed secrets sent: {0}",
    "whisper_ninjas_reached": "• People reached: {0}",

    # --- tutorial ---
    "whisper_tutorial_title": "🥷 How Ninja Secret works",
    "whisper_tutorial_how": "🎯 How to send a secret:\ntype `@ninjasecretbot` in any chat, then:",
    "whisper_tutorial_format": "📝 Basic format:\n`@ninjasecretbot [your message] [who it's for]`",
    "whisper_tutorial_examples": "🌙 Examples:\n• one person: `@ninjasecretbot secret message @alice`\n• with a user ID: `@ninjasecretbot secret message 6153949909`\n• several people: `@ninjasecretbot group news @bob,@charlie`\n• everyone: `@ninjasecretbot pizza time! @all`\n• with a timer: `@ninjasecretbot meet at 5pm @friend !t:3600`",
    "whisper_tutorial_features": "🔥 Special bits:\n• `!reveal` (`!r`) - shows who read it\n• `!delete` (`!d`, `!del`) - burns after reading\n• `!burn` (`!b`) - reveal + delete (max privacy)\n• `!timer:3600` (`!t:3600`) - expires in 1 hour\n• `!vip` (`!v`) - VIP styling\n• `!cute` (`!c`, `!love`, `!l`) - extra-cute styling",
    "whisper_tutorial_dual": "📢💭 Dual messages (new!):\n✨ simple: `public | private @targets`\n• `@ninjasecretbot hi all! | secret @user1,@user2`\n• `@ninjasecretbot public | private @team !vip`\n✨ advanced: `msg @group1 | msg @group2`\n• `@ninjasecretbot for alice @alice | for bob @bob`\n• `@ninjasecretbot hi @user1 | hi @user2,12345678`",
    "whisper_tutorial_advanced": "🎯 More examples:\n• `@ninjasecretbot confidential info @boss !reveal`\n• `@ninjasecretbot party at 8pm @friends !t:7200`\n• `@ninjasecretbot special announcement @all !v`\n• `@ninjasecretbot hi all | private note @user !c`\n• `@ninjasecretbot secret info @boss !r !v`",
    "whisper_tutorial_ready": "⭐ Ready when you are?",

    # --- styles ---
    "whisper_styles_title": "🌙 Fun secret styles",
    "whisper_styles_themes": "🎨 Available styles:",
    "whisper_styles_classic": "🤫💭 Classic secret (default)\nthe usual, no-frills delivery",
    "whisper_styles_vip": "👑⭐ VIP style (`!vip`, `!v`)\nextra polished look\nperfect for important news",
    "whisper_styles_cute": "🥷💕 Cute style (`!cute`, `!c`, `!love`, `!l`)\nplayful with hearts\ngreat for friendly messages",
    "whisper_styles_burn": "💀🔥 Burn mode (`!burn`, `!b`)\nshows who read & self-destructs\nmaximum privacy",
    "whisper_styles_reveal": "👀🤫 Reveal on read (`!reveal`, `!r`)\nshows who read without destroying\nname links to their profile",
    "whisper_styles_delete": "🔥💨 Delete mode (`!delete`, `!d`, `!del`)\nburns after reading, no reveal\nself-destructs quietly",
    "whisper_styles_timed": "⏰🥷 Timed secrets (`!timer:N`, `!t:N`)\nexpires after the time you set\nexamples: `!t:3600` (1 hour)",
    "whisper_styles_mix": "🌙 Mix & match:\nyou can stack modifiers!\n`@ninjasecretbot secret @user !v !t:1800`",
    "whisper_styles_creative": "⭐ Get creative with your secrets!",

    # --- help ---
    "whisper_help_title": "📜 Ninja Secret help",
    "whisper_help_need": "🆘 Need a hand?",
    "whisper_help_commands": "🎯 Quick commands:\n• `/start` - main dashboard\n• type `@ninjasecretbot` - make a secret",
    "whisper_help_docs": "📚 Docs:\n• inline tutorial available\n• examples in every response\n• error messages are helpful",
    "whisper_help_features": "🌙 What you can do:\n• ✅ single & multiple targets\n• ✅ dual messages (public | private)\n• ✅ reveal who read it (`!reveal`)\n• ✅ burn after reading (`!delete`)\n• ✅ both together (`!burn`)\n• ✅ timed expiry (`!t:N`)\n• ✅ fun styles (`!v`, `!c`)\n• ✅ your stats\n• ✅ achievements",
    "whisper_help_troubleshoot": "🔧 If something's off:\n• make sure usernames exist\n• use commas for several targets: `@user1,@user2`\n• timers are in seconds: `!t:3600` = 1 hour\n• double-check modifier spelling",
    "whisper_help_support": "💬 Support:\nmessage the bot owner if you need extra help!",
    "whisper_help_happy": "⭐ Enjoy sending secrets!",

    # --- settings ---
    "whisper_settings_title": "📜 Your settings",
    "whisper_settings_current": "⚙️ Current settings:\n• language: english 🇺🇸\n• notifications: on 🔔\n• achievement alerts: on 🏆\n• stats tracking: on 📊",
    "whisper_settings_coming": "🔮 Coming soon:\n• custom themes\n• notification preferences\n• privacy settings\n• export stats",
    "whisper_settings_expanded": "⭐ More settings are on the way!",

    # --- inline handler messages ---
    "whisper_invalid_format_title": "🙈 Format error",
    "whisper_invalid_format_desc": "Need both a message and who it's for!\nexample: secret message @username",
    "whisper_invalid_format_message": "🙈 **Format error!**\n\n🥷 You need both a message and who it's for.\n\n✅ **Correct format:**\n`@ninjasecretbot your secret message @username`\n`@ninjasecretbot your secret message 123456789`\n\n📝 **Examples:**\n• `@ninjasecretbot pizza party tonight @alice`\n• `@ninjasecretbot meeting at 3pm @bob,@charlie`\n• `@ninjasecretbot confidential info @boss !reveal`\n• `@ninjasecretbot party at 8pm @friends !t:3600`\n• `@ninjasecretbot announcement @all !v`\n\n⭐ Try again!",
    "whisper_try_again": "⚡ Try again",
    "whisper_no_targets_title": "🙈 No valid targets",
    "whisper_no_targets_desc": "Couldn't find any valid targets!\ncheck the usernames and try again.",
    "whisper_no_targets_message": "🙈 **No valid targets found!**\n\n🥷 Couldn't find anyone to send to.\n\n💡 **Tips:**\n• make sure the usernames exist: `@alice`\n• use commas for several: `@bob,@charlie`\n• use `@all` or `@everyone` for the whole group\n• the @ symbol is optional\n\n📝 **Examples:**\n• `@ninjasecretbot secret @realusername`\n• `@ninjasecretbot news @user1,@user2`\n• `@ninjasecretbot announcement @all`\n\n⭐ Try with valid usernames!",
    "whisper_message_too_long_title": "🙈 Message too long!",
    "whisper_message_too_long_desc": "Your message is {0} characters, but the max is {1}. Please shorten it!",
    "whisper_message_too_long_message": "🙈 **Message too long!**\n\n🥷 Your secret is **{0} characters** long, but the max is **{1} characters**.\n\n📏 **Trim {2} characters to send it.**\n\n💡 **Tips for shorter secrets:**\n• use abbreviations where you can\n• drop the unnecessary words\n• split it into a few whispers if needed\n\n⭐ Try a shorter one!",
    "whisper_try_shorter": "⚡ Try a shorter message",
    "whisper_something_wrong_title": "🙈 Something went wrong",
    "whisper_something_wrong_desc": "An error occurred. Please try again!",
    "whisper_something_wrong_message": "🙈 **Error!**\n\n🥷 Something went wrong while processing your secret.\n\n🔄 **Please try again!**\n\nIf it keeps happening, reach out to support.\n\n⭐ Thanks for your patience!",
}


def main():
    raw = open(SRC, encoding="utf8").read()
    old = yaml.safe_load(io.StringIO(raw))

    # 1. Build the new whisper block (fonted)
    new_w_lines = []
    for k in sorted(W):
        new_w_lines.append(yaml_line(k, safe_mbold(W[k])))

    # 2. Rebuild the whole file: non-whisper part (verbatim, keep fonted values)
    #    + the new whisper block
    lines = raw.split('\n')
    out = []
    in_w = False
    for ln in lines:
        if re.match(r'^whisper_[A-Za-z0-9_]+:', ln):
            in_w = True
            continue
        if in_w:
            # we are inside the old whisper section; skip until a non-whisper line
            # (in our generated file, whisper is the last block, so just skip)
            continue
        in_w = False
        out.append(ln)

    # drop trailing blank lines, add the new whisper block
    while out and out[-1].strip() == '':
        out.pop()
    out.append('')
    out.append('# Whisper strings (casual, fonted)')
    out.extend(new_w_lines)

    open(SRC, "w", encoding="utf8").write('\n'.join(out) + '\n')

    # 3. Report
    new = yaml.safe_load(open(SRC, encoding="utf8"))
    dropped = sorted(k for k in old if k.startswith('whisper_') and k not in W)
    print(f"Rewrote {len(W)} whisper keys. Dropped dead keys: {dropped}")


def yaml_line(key: str, value: str) -> str:
    """Emit `key: "value"` with proper YAML escaping. value is the final fonted text."""
    s = value.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
    return f'{key}: "{s}"'


if __name__ == "__main__":
    main()
