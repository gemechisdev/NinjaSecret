from typing import Union

from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from NinjaSecret import app

    

def help_pannel(_, START: Union[bool, int] = None):
    first = [InlineKeyboardButton(text=_["CLOSE_BUTTON"], callback_data=f"close")]
    back = [
        InlineKeyboardButton(
            text=_["BACK_BUTTON"],
            callback_data=f"settings_back_helper",
        ),
    ]
    mark = back if START else first

    def _btn(text_key, cb):
        return InlineKeyboardButton(text=_[text_key], callback_data=cb)

    upl = InlineKeyboardMarkup(
        [
            [
                _btn("H_B_3", "help_callback hb3"),
                _btn("H_B_4", "help_callback hb4"),
                _btn("H_B_5", "help_callback hb5"),
            ],
            [
                _btn("H_B_8", "help_callback hb8"),
                _btn("H_B_9", "help_callback hb9"),
                _btn("H_B_10", "help_callback hb10"),
            ],
            [
                _btn("H_B_11", "help_callback hb11"),
                _btn("H_B_12", "help_callback hb12"),
                _btn("H_B_13", "help_callback hb13"),
            ],
            [
                _btn("H_B_14", "help_callback hb14"),
                _btn("H_B_15", "help_callback hb15"),
            ],
            mark,
        ]
    )
    return upl


def help_back_markup(_):
    upl = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text=_["BACK_BUTTON"],
                    callback_data=f"settings_back_helper",
                ),
            ]
        ]
    )
    return upl


def private_help_panel(_):
    buttons = [
        [
            InlineKeyboardButton(
                text=_["S_B_4"],
                url=f"https://t.me/{app.username}?start=help",
            ),
        ],
    ]
    return buttons
