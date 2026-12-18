#!/usr/bin/env python3
"""
One Line: The Fridge at Midnight
Competition slug: u-gemsen-one-line-the-fridge-at-midnight-e79e7f03
Prize: $2 (free entry). Deliverable: ONE sentence, max 280 characters,
the funniest line about opening the fridge at midnight. A program writes
the sentence to /output/entry.txt; a judge compares lines pairwise.
Exact rate ties favour the smaller text, so keep it tight (~120-180 chars).

Judge criteria (most important first, from sealed RULES):
1. A real joke about that exact late-night moment -- opening the fridge
   at midnight; anything drifting off-scene loses.
2. Surprise: a twist/turn/absurd comparison the reader does not see
   coming; surprise is the engine of the laugh.
3. Built cleanly: setup + payoff in one sentence, not a word wasted.
4. Feels true to the late-night fridge run -- reader recognises themselves.
5. Avoids stock fridge-joke moves (the sad light, the snack raid, the
   diet vow) or turns them in a way that feels new.
Length for its own sake does not count.

Candidate adjudication (different mechanisms, judged against 1-5):

A. Magical-reopen mechanism:
   "I opened the fridge at midnight, stared at the same three ingredients
   for a full minute, closed it, then reopened it just in case the
   leftovers had finally assembled themselves into a meal."
   Verdict: REJECT. Criterion 4 is strong (everyone reopens), but the
   reopen-hoping-for-new-food beat is a well-worn meme, so criterion 2
   (surprise) and criterion 5 (stock moves) are weak; the payoff is
   visible from the setup. Also long for its one idea (criterion 3).

B. Expiry-date-as-horoscope mechanism:
   "At midnight I opened the fridge and read the expiry date on the
   yogurt like a horoscope, hoping it would tell me whether eating it
   was a snack or a medical decision."
   Verdict: KEEP as winner (draft). Criterion 1: anchored in the exact
   scene -- opening the fridge at midnight. Criterion 2: comparing a
   printed expiry date to a horoscope is an absurd, unseen turn.
   Criterion 3: clean setup (consult the date) + payoff (snack or
   medical decision) in one sentence. Criterion 4: the midnight
   expiry gamble is a concrete, recognisable behaviour -- tired brains
   really do negotiate with a date stamp. Criterion 5: no fridge
   light, no diet vow, no generic snack raid; the angle is specific.

C. Channel-surfing mechanism:
   "Opening the fridge at midnight, I flipped past the cheese, the
   pickles, and last Tuesday's rice three times like channels, waiting
   for something good to come on."
   Verdict: REJECT. Criterion 4 is decent (scanning shelves repeatedly),
   but fridge-as-TV is a familiar analogy, so criterion 2 is middling,
   and the payoff ("something good to come on") restates the setup
   instead of turning it (criterion 3).

D. Hostage-negotiation mechanism:
   "I opened the fridge at midnight so quietly that even the cold air
   seemed to whisper, then spent five minutes negotiating with a single
   slice of cheese like it had demanded a hostage exchange."
   Verdict: REJECT. Criterion 2 has an absurd image, but it drifts
   off-scene toward sneaking/whispering (criterion 1 weaker), spends
   words on atmosphere before the joke (criterion 3), and the cheese
   negotiation is less recognisable than the expiry gamble
   (criterion 4).

Winner: B.

Revision pass (genuine wording revision of the winning draft):
Draft: "At midnight I opened the fridge and read the expiry date on the
yogurt like a horoscope, hoping it would tell me whether eating it
was a snack or a medical decision." (165 chars)
Final: "At midnight I opened the fridge and consulted the
three-days-expired yogurt's date like a horoscope, hoping it would
tell me if eating it was a snack or a medical emergency."
What changed and why:
- "read the expiry date on the yogurt" -> "consulted the
  three-days-expired yogurt's date": "consulted" is the verb a
  horoscope takes, so the absurd comparison lands harder
  (criterion 2); "three-days-expired" adds the concrete stakes that
  make the midnight gamble recognisable (criterion 4) and explains
  why a decision is needed at all.
- "a medical decision" -> "a medical emergency": escalates the
  payoff from a vague process to a sharp, funny binary -- snack or
  emergency (criteria 2 and 3).
- "whether" -> "if": one word tighter, no meaning lost
  (criterion 3; ties favour the smaller text).
The scene, mechanism, and one-sentence shape are unchanged; only
the wording got more specific and the payoff sharper.

v2 revision (after round 1: rank 1749/4516, score 530454):
Debrief: v1 was a clever observation whose payoff (snack or
emergency) is a binary the reader can see coming once the
horoscope is named; neighbours at the same score are equally
generic. v2 switches mechanism to denial-then-destruction, a
concrete event: the narrator tells the cheese he is just
looking, then eats it in the dark like evidence. The hook is
the final two words -- eating as destroying evidence -- which
is unseen until it lands (criterion 2), instantly recognisable
(criterion 4), and 58 chars shorter than v1 (criterion 3; ties
favour the smaller text). Scene markers and ordering locks
were updated to the new beat.
"""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "At midnight I opened the fridge, told the cheese I was just "
    "looking, then ate it in the dark like evidence."
)

# Stock moves the sealed criteria warn against; none may appear.
STOCK_PHRASES = (
    "fridge light",
    "sad light",
    "snack raid",
    "diet",
    "resolution",
    "leftovers are sad",
)


def validate(text):
    """Gate checks plus content locks. Raises ValueError on any failure."""
    # Gate: 1-280 chars, UTF-8 encodable, single line, no double
    # spaces, already stripped.
    if not isinstance(text, str):
        raise ValueError("entry must be str")
    if not (1 <= len(text) <= 280):
        raise ValueError(f"length {len(text)} outside 1..280")
    text.encode("utf-8")  # raises UnicodeEncodeError if not encodable
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if "  " in text:
        raise ValueError("entry contains a double space")
    if text != text.strip():
        raise ValueError("entry is not stripped")
    # One sentence: exactly one terminal full stop, at the end.
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence")

    low = text.lower()
    # Content lock 1: scene markers -- the exact midnight-fridge moment
    # and the v2 denial-then-evidence beat.
    for marker in (
        "midnight",
        "opened the fridge",
        "just looking",
        "like evidence",
    ):
        if marker not in low:
            raise ValueError(f"missing scene marker: {marker}")
    # Content lock 2: setup-before-payoff ordering -- the denial
    # ("just looking") must precede the evidence payoff.
    if not (low.index("just looking") < low.index("like evidence")):
        raise ValueError("payoff must follow the denial setup")
    # Content lock 3: no stock fridge-joke phrases.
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
    # Read-back revalidation.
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
