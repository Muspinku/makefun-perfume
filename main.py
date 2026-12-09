"""The How to Make Madam Moiselle Perfume entry for make.fun.

Writes exactly one short DIY perfume recipe (the champion, chosen by an
internal position-swapped pairwise tournament over 10 candidates plus
3 surgical punch-up edits) to /output/entry.txt. Deterministic,
stdlib-only, no network, no LLM calls at runtime, no stdout.
"""

import os
import re
import sys

ENTRY = (
    "Top: bergamot 8, orange 6, mandarin 4, orange blossom 3 drops in "
    "10ml perfumer's alcohol. Heart: Turkish rose 4, jasmine 3, ylang "
    "ylang 2, mimosa 2. Base: patchouli 3, vanilla 2, vetiver 2, tonka "
    "1, opoponax 1, white musk 2. Macerate 4 weeks, shake daily; "
    "patch-test first."
)

# The 14 public notes from the brief, in layer order. Every one must be
# present with its exact spelling; the top-note "orange" must appear as
# a standalone note (followed by its drop count), not only inside
# "orange blossom".
NOTES = (
    "orange",
    "mandarin",
    "bergamot",
    "orange blossom",
    "turkish rose",
    "jasmine",
    "ylang ylang",
    "mimosa",
    "patchouli",
    "white musk",
    "vanilla",
    "vetiver",
    "tonka",
    "opoponax",
)

# Common perfume notes NOT in the brief. None may appear: inventing
# ingredients outside the official profile loses criterion 2 outright.
BLOCKED_INGREDIENTS = (
    "lavender",
    "sandalwood",
    "lemon",
    "lime",
    "grapefruit",
    "cedar",
    "amber",
    "oud",
    "cinnamon",
    "clove",
    "pepper",
    "neroli",
    "petitgrain",
    "iris",
    "violet",
    "lily",
    "gardenia",
    "tuberose",
    "saffron",
    "cardamom",
    "nutmeg",
    "benzoin",
    "labdanum",
    "oakmoss",
    "civet",
    "rosewood",
    "geranium",
    "chamomile",
    "eucalyptus",
)


def _check_shape(text):
    """Gate shape: 1-280 UTF-8 chars, plain ASCII, no line break, unpadded."""
    if not isinstance(text, str):
        raise ValueError("entry must be str")
    if not text or text != text.strip() or not text.strip():
        raise ValueError("entry must be non-empty, non-whitespace, unpadded")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must contain no line break")
    if len(text) > 280:
        raise ValueError("entry exceeds 280 characters")
    if not text.isascii():
        raise ValueError("entry must be plain ASCII (bytes equal characters)")
    return True


def _check_notes(text):
    """Fidelity: all 14 public notes present with exact spelling."""
    low = text.lower()
    for note in NOTES:
        if note == "orange":
            if not re.search(r"\borange \d", low):
                raise ValueError("top-note 'orange' missing as a standalone note")
        elif note not in low:
            raise ValueError("note missing from entry: %s" % note)
    return True


def _check_no_foreign_ingredients(text):
    """No invented ingredients outside the official 14-note profile."""
    low = text.lower()
    for bad in BLOCKED_INGREDIENTS:
        if re.search(r"\b" + bad + r"\b", low):
            raise ValueError("ingredient outside the official profile: %s" % bad)
    return True


def _check_steps_and_safety(text):
    """Followability + safety: maceration, patch-test, exact proportions."""
    low = text.lower()
    if "macerate" not in low:
        raise ValueError("maceration step missing")
    if "patch-test" not in low:
        raise ValueError("safety note missing")
    if "a few drops" in low or "some drops" in low:
        raise ValueError("proportions must be exact, never vague")
    return True


def check_entry(text):
    """Gate guard: shape + 14/14 notes + no foreign ingredients + steps/safety."""
    _check_shape(text)
    _check_notes(text)
    _check_no_foreign_ingredients(text)
    _check_steps_and_safety(text)
    return True


def main():
    check_entry(ENTRY)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, "entry.txt")
    os.makedirs(out_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    os.chmod(path, 0o644)
    with open(path, "r", encoding="utf-8", newline="") as f:
        back = f.read()
    if back != ENTRY:
        raise ValueError("read-back mismatch")
    return 0


if __name__ == "__main__":
    sys.exit(main())
