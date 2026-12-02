"""Convert ASCII text to the math-italic "𝚏𝚘𝚗𝚝" style used across NinjaSecret UI.

Mapping verified against the canonical samples:
    "this font for you!" -> "𝚃𝚑𝚒𝚜 𝚏𝚘𝚗𝚝 𝚏𝚘𝚛 𝚢𝚘𝚞!"
    "Secret for you!"    -> "𝚂𝚎𝚌𝚛𝚎𝚝 𝚏𝚘𝚛 𝚢𝚘𝚞!"

Rules:
    A-Z (uppercase) -> Math Monospace Capital  (base U+1D670)
    a-z (lowercase) -> Math Bold Small         (base U+1D68A, y = U+1D6A2)
    0-9             -> Math Bold Digit         (base U+1D7CE)
    everything else (emoji, symbols, markdown, whitespace) is kept as-is.
"""

# Lowercase math-bold (𝚏𝚘𝚗𝚝). y is the special one (𝚢).
_SMALL = {c: (chr(0x1D6A2) if c == "y" else chr(0x1D68A + (ord(c) - 97)))
          for c in "abcdefghijklmnopqrstuvwxyz"}

# Uppercase math monospace caps.
_CAPS = {c: chr(0x1D670 + (ord(c) - 65)) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}

# Digits.
_DIGIT = {str(i): chr(0x1D7CE + i) for i in range(10)}


def mbold(text: str) -> str:
    """Return *text* with ASCII letters/digits rendered in the 𝚏𝚘𝚗𝚝 style.

    Non-ASCII characters (emoji, punctuation, markdown markers, whitespace)
    pass through unchanged so formatting and symbols keep working.
    """
    out = []
    for ch in text:
        if ch in _SMALL:
            out.append(_SMALL[ch])
        elif ch in _CAPS:
            out.append(_CAPS[ch])
        elif ch in _DIGIT:
            out.append(_DIGIT[ch])
        else:
            out.append(ch)
    return "".join(out)


def safe_mbold(text: str) -> str:
    """Like :func:`mbold` but leaves Python ``.format()`` placeholders
    (``{0}``, ``{1}``, ``{name}``) untouched so string formatting still works."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] == "{":
            j = i + 1
            while j < n and text[j] not in "}":
                j += 1
            if j < n:
                out.append(text[i:j + 1])  # keep {0} verbatim
                i = j + 1
                continue
        out.append(mbold(text[i]))
        i += 1
    return "".join(out)


# Sanity checks (run with: python -m strings.font)
if __name__ == "__main__":
    checks = [
        ("This font for you!", "𝚃𝚑𝚒𝚜 𝚏𝚘𝚗𝚝 𝚏𝚘𝚛 𝚢𝚘𝚞!"),
        ("Secret for you!", "𝚂𝚎𝚌𝚛𝚎𝚝 𝚏𝚘𝚛 𝚢𝚘𝚞!"),
        ("ready to send?", "𝚛𝚎𝚊𝚍𝚢 𝚝𝚘 𝚜𝚎𝚗𝚍?"),
    ]
    for src, want in checks:
        got = mbold(src)
        assert got == want, f"FAIL {src!r}: got {got!r} want {want!r}"
        print(f"OK  {src!r:20} -> {got}")
