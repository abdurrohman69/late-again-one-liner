#!/usr/bin/env python3
"""Late Again: pick one excuse for arriving late and write it out.

Judge order: excuse for arriving late, laugh on first read, plausible
and sayable, fresh and specific, lands fast. Gate: one sentence,
1..140 characters of UTF-8 at /output/entry.txt. Stdlib only.
"""

import os
import re
import sys

LIMIT = 140
DEST = "/output/entry.txt"

# Six finalists from a sixteen-draft pool. Stock premises (traffic,
# alarm, late bus, dog ate it, car trouble) were banned up front.
FINALISTS = (
    "My Roomba locked itself in the bathroom with my only shoes at "
    "7:40, and I had to negotiate through the door.",
    "An old man handed me his grocery bag at 8:12 and walked off "
    "like I was his grandson, so I carried it home.",
    "I presented my badge to the identical building next door for "
    "15 minutes before security told me we moved in March.",
    "The elevator stopped between floors 6 and 7 for 20 minutes, "
    "and the emergency button just plays hold music.",
    "I held the elevator for a woman with 14 grocery bags, and she "
    "turned out to live on every floor.",
    "I left at 7:30, but my building's revolving door returned me "
    "to the lobby three times like a refund.",
)

# Blind swap-order duel record from candidates-log.md: wins, losses.
# Split pairs counted as ties and the tied lines were dropped.
DUELS = {
    0: (6, 0),   # beat elevator 2-0, grandson 2-0, badge 2-0
    1: (1, 3),
    2: (1, 3),
    3: (0, 2),
    4: (1, 1),
    5: (1, 1),
}

STOCK = ("traffic", "alarm", "overslept", "bus was late", "dog ate",
         "flat tire", "car broke")


def one_sentence(text):
    body = text[:-1] if text.endswith(".") else text
    return not re.search(r"[.!?]", body)


def rating(index, text):
    """Duel record first, then exact-detail and stock checks."""
    wins, losses = DUELS[index]
    points = 10 * wins - 10 * losses
    # Exact clock times and counts earn their keep in the punchline.
    points += 3 * len(re.findall(r"\d+:\d{2}|\b\d+\b", text))
    points -= 25 * sum(word in text.lower() for word in STOCK)
    if len(text) > LIMIT or not one_sentence(text):
        points -= 1000
    return points


def champion():
    scored = [(rating(i, t), t) for i, t in enumerate(FINALISTS)]
    scored.sort(reverse=True)
    return scored


def check(text):
    if not text.strip():
        raise ValueError("empty entry")
    if len(text) > LIMIT:
        raise ValueError(f"{len(text)} chars, limit is {LIMIT}")
    if not one_sentence(text):
        raise ValueError("entry must be one sentence")
    return text


def main():
    dest = os.environ.get("ENTRY_OUTPUT", DEST)
    ranked = champion()
    entry = check(ranked[0][1])
    folder = os.path.dirname(dest)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write(entry)
    with open(dest, encoding="utf-8") as fh:
        if fh.read() != entry:
            raise ValueError("written entry does not match champion")
    for points, text in ranked:
        print(f"[{points:4d}] {len(text):3d} chars  {text}")
    print(f"wrote {len(entry)} chars to {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
