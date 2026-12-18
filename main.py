#!/usr/bin/env python3
"""
One Line: The Fridge at Midnight (v2)
Slug: u-gemsen-one-line-the-fridge-at-midnight-e79e7f03
Prize: $2, free entry. Deliverable: one sentence, at most 280
characters, the funniest line about opening the fridge at midnight.
This program writes the sentence to entry.txt; a judge compares
lines pairwise, and exact rate ties favour the smaller text.

What the judge rewards, in order:
1. A real joke about that exact late-night moment.
2. Surprise: a turn the reader does not see coming.
3. Clean construction: setup plus payoff, no wasted words.
4. Recognition: the reader has done this exact thing.
5. No stock moves (the sad light, the snack raid, the diet vow).

Round 1 debrief (v1 ranked 1749 of 4516, score 530454):
v1 consulted an expired yogurt's date like a horoscope. It is a
clever observation, but once the horoscope is named the payoff
(snack or medical emergency) is a binary the reader can predict,
and the entries ranked beside it are equally generic. The fix is
a concrete event with the twist saved for the final two words.

v2 mechanism, denial then destruction:
The narrator tells the cheese he is just looking -- the lie every
midnight fridge visitor tells -- then eats it in the dark like
evidence. Eating becomes destroying evidence, which is unseen
until it lands (surprise), instantly recognisable (recognition),
and the whole line is 107 characters, 58 shorter than v1
(construction; ties favour the smaller text). Two rival
mechanisms were considered and dropped: reopening the fridge in
case new food appeared (a worn meme, payoff visible early) and
flipping shelves like TV channels (a familiar analogy whose
payoff restates its setup).

The validator below enforces the gate (one sentence, 1-280
characters, single line) plus content locks: the midnight scene
markers must be present, the denial must precede the evidence
payoff, and no stock phrase may appear. The write is atomic and
the file is read back and revalidated before the program exits.
"""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "At midnight I opened the fridge, told the cheese I was just "
    "looking, then ate it in the dark like evidence."
)

STOCK_PHRASES = (
    "fridge light",
    "sad light",
    "snack raid",
    "diet",
    "resolution",
    "leftovers are sad",
)


def validate(text):
    """Raise ValueError unless text passes the gate and locks."""
    if not isinstance(text, str):
        raise ValueError("entry must be str")
    if not (1 <= len(text) <= 280):
        raise ValueError(f"length {len(text)} outside 1..280")
    text.encode("utf-8")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if "  " in text:
        raise ValueError("entry contains a double space")
    if text != text.strip():
        raise ValueError("entry is not stripped")
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence")

    low = text.lower()
    for marker in ("midnight", "opened the fridge", "just looking",
                   "like evidence"):
        if marker not in low:
            raise ValueError(f"missing scene marker: {marker}")
    if not (low.index("just looking") < low.index("like evidence")):
        raise ValueError("payoff must follow the denial setup")
    for phrase in STOCK_PHRASES:
        if phrase in low:
            raise ValueError(f"stock phrase present: {phrase}")
    return text


def choose_output_dir():
    for candidate in ("/output", "output"):
        path = Path(candidate)
        if path.is_dir():
            return path
    return Path("output")


def write_entry(text):
    validate(text)
    out_dir = choose_output_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    target = out_dir / "entry.txt"
    fd, tmp_name = tempfile.mkstemp(dir=str(out_dir), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    try:
        os.chmod(target, 0o644)
    except OSError:
        pass
    read_back = target.read_text(encoding="utf-8").rstrip("\n")
    validate(read_back)
    if read_back != text:
        raise ValueError("read-back mismatch")
    return target


def main():
    target = write_entry(ENTRY)
    print(f"wrote {target}: {ENTRY}")


if __name__ == "__main__":
    main()
