#!/usr/bin/env python3
"""
One Line: The Fridge at Midnight (v3)
Slug: u-gemsen-one-line-the-fridge-at-midnight-e79e7f03
Prize: $2, free entry. Deliverable: one sentence, 1-280
characters, the funniest line about opening the fridge at
midnight. This program writes the sentence to entry.txt; a
judge compares lines pairwise, and exact rate ties favour
the smaller text.

What the judge rewards, in order:
1. A real joke about that exact late-night moment.
2. Surprise: a turn the reader does not see coming.
3. Clean construction: setup plus payoff, no wasted words.
4. Recognition: the reader has done this exact thing.
5. No stock moves (the sad light, the snack raid, the diet vow).

Round history:
- v1 (expiry date read like a horoscope) ranked 1749 of 4516,
  score 530454: an observation whose binary payoff the reader
  predicts as soon as the simile lands.
- v2 (told the cheese "just looking", ate it like evidence)
  ranked 721 of 5175 in round 2, score 561196. A big climb,
  but nowhere near the top-50 line that would prove the
  mechanism. The board around rank 721 shows why: "Every
  Leftover Has an Alibi" (720), "v6 raccoon in witness
  protection" (722), "No plate, no witnesses, legally just a
  rumor" (724) and "Fridge at midnight: pickle custody
  negotiation" (718) all crowd the same crime/evidence/alibi
  family, with raccoon and personified-food titles ("Fridge
  Midnight Shredded Cheese Raccoon", 717; "The pickles reply
  first", 719) filling the rest of the band. v2 was competing
  against its own cousins; polishing it further polishes the
  crowd. The adjudication switch set before round 2 was
  explicit: top 50 iterates the denial/evidence family,
  51-1748 switches mechanism, worse than 1749 kills the
  family outright. 721 lands in the middle band, so v3
  switches mechanism.

v3 mechanism, the portion lie exposed by its own debris:
The narrator opens the fridge for one grape -- the smallest
honest-sounding portion there is -- and closes it holding an
empty stem like a receipt. The stem is the joke's evidence,
but of an accounting kind, not a crime kind: it itemises
exactly how much "one grape" turned out to be. Recognition
is immediate (everyone has eaten the whole bunch one grape
at a time), the turn is saved for the final two words, and
the line is 97 characters, 10 shorter than v2. Candidate
adjudication: the roommate-leftovers rearrangement line was
dropped because it stays in v2's crime/cover-up family and
would fall with it; the blackout cheese-wrapper line (waking
on the couch, wrapper on cheek) was the runner-up and stays
on the bench because its dream-eating scene is less universal
than the portion lie; reopening the fridge for new food and
shelf-as-TV-channels remain retired stock.

The validator below enforces the gate (one sentence, 1-280
characters, single line) plus content locks: the midnight
scene markers must be present, the beats must run portion
claim -> fridge closed -> stem payoff, the retired v1/v2
mechanisms must not creep back in, and no stock phrase may
appear. The write is atomic and the file is read back and
revalidated before the program exits.
"""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "At midnight I opened the fridge for one grape and closed "
    "it holding an empty stem like a receipt."
)

STOCK_PHRASES = (
    "fridge light",
    "sad light",
    "snack raid",
    "diet",
    "resolution",
    "leftovers are sad",
)

# Mechanisms retired by the round-2 debrief; none may return.
RETIRED_PHRASES = (
    "horoscope",
    "like evidence",
    "just looking",
    "alibi",
    "witness",
    "raccoon",
    "custody",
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
    for marker in ("midnight", "opened the fridge", "one grape",
                   "empty stem", "like a receipt"):
        if marker not in low:
            raise ValueError(f"missing scene marker: {marker}")
    # Beat order: portion claim, then the fridge closes, then
    # the stem payoff in the final words.
    if not (low.index("one grape") < low.index("closed it")
            < low.index("empty stem") < low.index("like a receipt")):
        raise ValueError("beats out of order: claim, close, stem, payoff")
    if not low.endswith("like a receipt."):
        raise ValueError("payoff must land in the final two words")
    # Second-pass hardening (v3 revision pass):
    # - The portion lie only works singular: "one grape" must
    #   appear exactly once and never pluralise.
    # - The eating must stay implied by the stem; naming it
    #   ("ate", "eaten", "bunch") spends the inference the
    #   reader is supposed to make at the payoff.
    # - The debris must be in hand as the door closes
    #   ("holding"), so proof and lie share one moment.
    # - Plain ASCII keeps the byte count honest for the
    #   smaller-text tiebreak.
    if low.count("one grape") != 1 or "grapes" in low:
        raise ValueError("portion claim must stay singular: one grape")
    for giveaway in ("ate", "eaten", "bunch", "whole"):
        if giveaway in low:
            raise ValueError(f"eating must stay implied, found: {giveaway}")
    if "holding" not in low:
        raise ValueError("stem must be held as the fridge closes")
    if not text.isascii():
        raise ValueError("entry must be plain ASCII")
    for phrase in STOCK_PHRASES + RETIRED_PHRASES:
        if phrase in low:
            raise ValueError(f"retired/stock phrase present: {phrase}")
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
    print(f"wrote {target} ({len(ENTRY)} chars): {ENTRY}")


if __name__ == "__main__":
    main()
