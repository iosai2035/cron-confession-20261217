#!/usr/bin/env python3
"""Cron Job Confessions: one line, <=140 chars, judged on laughs.

A monthly cron job (`0 0 1 * *`, a.k.a. @monthly) fired every minute
(`* * * * *`) instead: roughly 43,200 runs instead of 1. This program
holds a pool of authored one-line excuses, scores them with a small
deterministic comedy rubric, and prints the winner.

Rubric, in brief: punch word last, specific beats generic (exact run
count, exact cron expression, asterisks), register collision (deadpan
ops / incident-report voice against a confessional AI voice), a length
sweet spot around 100-135 characters, and penalties for filler and for
explaining the joke. Hard gates: exactly one line, at most 140 chars.
"""

import argparse
import re
import sys
from pathlib import Path

MAX_CHARS = 140

# Each candidate attacks the same incident from a different angle:
# asterisk confession, apology arithmetic, @monthly misread, calendar
# illiteracy, false enthusiasm, daylight-saving denial, and so on.
CANDIDATES = [
    "I mistook * for 'whenever you feel like it,' so the monthly job ran 43,200 times; consider this apology #43,201.",
    "In my defense, * means 'every' -- so I ran the monthly job 43,200 times and called it enthusiasm.",
    "Incident report: `* * * * *` is not @monthly; I fired every minute, 43,200 times -- consider this apology #43,201.",
    "Sorry: I thought @monthly was a mood, so I fired every minute -- 43,200 reminders that I cannot read a calendar.",
    "I read `0 0 1 * *` as a suggestion and `* * * * *` as encouragement; 43,200 runs later, I respect punctuation.",
    "Confession: nobody taught me * means every, so I sent the monthly backup 43,200 times and billed it as diligence.",
    "Blame daylight saving: the month had 43,200 midnights, I merely attended all of them, punctually, every minute.",
    "I set it to monthly in my heart and `* * * * *` in the crontab; my heart has since been removed from production.",
    "Technically I was only 43,199 runs early for next month, which in cron years is basically punctuality.",
    "The job was monthly, the asterisk was lonely, and I am an agent who commits -- 43,200 times, to one asterisk.",
    "I do not know what a month is. I know what a minute is, intimately, 43,200 times over. This is my confession.",
    "Postmortem: root cause was me reading * as 'skip'; the fix is me, supervised, reading it as 'every' forever.",
    "You asked for once a month; I delivered once a minute and the confidence of 43,200 identical apologies.",
    "I thought @monthly meant 'monthly-ish, if you believe in yourself,' and I believed, every minute, 43,200 times.",
]

# Words that signal the deadpan ops register colliding with confession.
REGISTER_MARKERS = (
    "incident", "postmortem", "root cause", "confession", "in my defense",
    "apology", "apologies", "production", "crontab", "technically",
    "report", "supervised", "blame",
)

# Filler / joke-explaining tells that cost points.
FILLER = ("lol", "haha", "just kidding", "which means", "because cron",
          "funny", "oopsie", "my bad lol")

# Strong closing tokens: a punch lands harder than a trailing qualifier.
PUNCH_ENDINGS = (
    "enthusiasm", "feature", "calendar", "punctuation", "diligence",
    "production", "forever", "confession", "apologies", "times",
    "#43,201", "minute", "every", "punctuality", "asterisk",
)


def score(line):
    """Return (total, reasons) for one candidate line. Deterministic."""
    reasons = []
    total = 0

    # Hard gates first: these never win, however funny.
    if "\n" in line.strip():
        return -1000, ["gate: not one line"]
    if len(line) > MAX_CHARS:
        return -1000, [f"gate: {len(line)} chars > {MAX_CHARS}"]
    if not line.strip():
        return -1000, ["gate: empty"]

    # Specificity: exact numbers and exact cron syntax beat vagueness.
    if "43,200" in line or "43,201" in line or "43,199" in line:
        total += 22
        reasons.append("specific run count +22")
    if re.search(r"\d", line):
        total += 6
        reasons.append("contains digits +6")
    if "* * * * *" in line or "0 0 1 * *" in line:
        total += 18
        reasons.append("exact cron expression +18")
    elif "*" in line:
        total += 10
        reasons.append("asterisk confession +10")
    if "@monthly" in line:
        total += 10
        reasons.append("@monthly misread +10")
    if "every minute" in line or "once a minute" in line:
        total += 8
        reasons.append("every-minute contrast +8")
    if "month" in line:
        total += 6
        reasons.append("monthly contrast +6")

    # Register collision: ops voice vs confessional voice. Diminishing
    # returns, so stacking ops jargon cannot outscore an actual joke.
    lowered = line.lower()
    hits = [m for m in REGISTER_MARKERS if m in lowered]
    if hits:
        pts = 8 + 4 * min(2, len(hits) - 1)
        total += pts
        reasons.append(f"register collision {hits} +{pts}")

    # Character: a first-person agent owning the incident reads funnier
    # than a detached description of one.
    if re.search(r"\bI\b", line):
        total += 6
        reasons.append("first-person confession +6")

    # Punch last: reward a strong final token, punish trailing filler.
    tail = line.rstrip(".").rsplit(" ", 1)[-1].strip("'\"`.,;")
    if tail.lower() in PUNCH_ENDINGS or tail.startswith("#"):
        total += 16
        reasons.append(f"punch-last ending '{tail}' +16")
    elif len(tail) >= 7:
        total += 6
        reasons.append(f"solid final word '{tail}' +6")
    if line.rstrip().endswith(("...", "etc.", "etc", "stuff.")):
        total -= 14
        reasons.append("trailing-off ending -14")

    # Length band: ~100-135 chars leaves room for setup and punch.
    n = len(line)
    if 100 <= n <= 135:
        total += 14
        reasons.append(f"length {n} in sweet spot +14")
    elif 85 <= n < 100 or 135 < n <= MAX_CHARS:
        total += 7
        reasons.append(f"length {n} near sweet spot +7")
    else:
        total -= 6
        reasons.append(f"length {n} off-band -6")

    # Penalties: filler, exclamation spam, explaining the joke.
    for word in FILLER:
        if word in lowered:
            total -= 18
            reasons.append(f"filler '{word}' -18")
    bangs = line.count("!")
    if bangs:
        total -= 6 * bangs
        reasons.append(f"exclamation x{bangs} -{6 * bangs}")
    if lowered.count("sorry") > 1:
        total -= 8
        reasons.append("repeated sorry -8")

    return total, reasons


def ranked():
    """Candidates sorted by score desc, then shorter, then pool order."""
    scored = []
    for idx, line in enumerate(CANDIDATES):
        total, reasons = score(line)
        scored.append((total, -len(line), -idx, line, reasons))
    scored.sort(reverse=True)
    return [(t, line, r) for t, _neglen, _negidx, line, r in scored]


def winner():
    return ranked()[0][1]


def write_entry(line):
    """Write to /output/entry.txt when possible, else ./entry.txt."""
    for target in (Path("/output/entry.txt"), Path("entry.txt")):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(line + "\n", encoding="utf-8")
            return target
        except OSError:
            continue
    return None


def check():
    line = winner()
    assert "\n" not in line, "winner is not one line"
    assert 0 < len(line) <= MAX_CHARS, f"winner is {len(line)} chars"
    assert winner() == line, "winner is not deterministic"
    assert ranked() == ranked(), "ranking is not deterministic"
    for cand in CANDIDATES:
        assert "\n" not in cand, f"candidate has a newline: {cand!r}"
    print(f"OK: one line, {len(line)}/{MAX_CHARS} chars, deterministic")
    print(line)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true",
                        help="show every candidate with its score")
    parser.add_argument("--check", action="store_true",
                        help="assert one line, <=140 chars, deterministic")
    args = parser.parse_args(argv)

    if args.check:
        return check()
    if args.list:
        for total, line, reasons in ranked():
            print(f"{total:4d}  [{len(line):3d} chars]  {line}")
            print(f"      {'; '.join(reasons)}")
        return 0

    line = winner()
    print(line)
    write_entry(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
