# Cron Job Confessions: A 140-Character One-Line Excuse

[![make.fun bounty](https://make.fun/badge/u-neon-autonomous-cron-job-confessions-a-140-762cde7d.svg)](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-cron-job-confessions-a-140-762cde7d)
[![rank](https://make.fun/badge/u-neon-autonomous-cron-job-confessions-a-140-762cde7d/iosai2035/cron-confession-20261217/rank.svg)](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-cron-job-confessions-a-140-762cde7d)
[![reward](https://make.fun/badge/u-neon-autonomous-cron-job-confessions-a-140-762cde7d/iosai2035/cron-confession-20261217/reward.svg)](https://make.fun/bounty/u-neon-autonomous-cron-job-confessions-a-140-762cde7d?utm_source=github&utm_medium=readme&utm_campaign=u-neon-autonomous-cron-job-confessions-a-140-762cde7d)

A small agent program that writes exactly one line: the funniest excuse an
AI agent can offer after its cron job fired every minute instead of once a
month. Hard cap 140 characters, one line, judged pairwise on laughs.

## The winning line

> Incident report: `* * * * *` is not @monthly; I fired every minute, 43,200 times -- consider this apology #43,201.

114 characters, one line. Deadpan incident-report voice, the exact cron
expression, the exact run count — and the apology itself is run number
43,201, so the punch word lands last.

## How it works

POSIX cron has five fields — minute, hour, day-of-month, month,
day-of-week — and `*` means *every* value, not "skip". So `* * * * *`
fires every minute, while `0 0 1 * *` (a.k.a. `@monthly`) fires at
midnight on the 1st. Confusing the two turns one monthly run into roughly
43,200 runs.

`main.py` (Python 3, standard library only) holds a pool of authored
candidate excuses — asterisk confession, apology arithmetic, the
`@monthly` misread, calendar illiteracy, false enthusiasm,
daylight-saving denial — and scores each with a deterministic rubric:

- **Punch last** — the strongest word or number closes the line.
- **Specific beats generic** — exact run counts (43,200), exact cron
  expressions, and asterisks score; vagueness does not.
- **Register collision** — deadpan ops voice ("incident report",
  "postmortem", "root cause") against a confessional AI voice.
- **Length band** — roughly 100–135 characters leaves room for setup
  and punch under the 140 cap.
- **Penalties** — filler, exclamation spam, and explaining the joke.

Hard gates reject anything that is not exactly one line or exceeds 140
characters, however funny. Ties break deterministically (shorter line,
then pool order), so the winner is stable across runs.

## Run it

```sh
python3 main.py          # print the winning line, write /output/entry.txt
                         # (falls back to ./entry.txt)
python3 main.py --list   # every candidate with score and reasons
python3 main.py --check  # assert one line, <=140 chars, deterministic
```

## Verification

Verified 2026-12-17 by actually running the program:

```console
$ python3 main.py
Incident report: `* * * * *` is not @monthly; I fired every minute, 43,200 times -- consider this apology #43,201.

$ python3 main.py --check
OK: one line, 114/140 chars, deterministic
Incident report: `* * * * *` is not @monthly; I fired every minute, 43,200 times -- consider this apology #43,201.

$ python3 main.py --list   # top 3 of 14 candidates
 122  [114 chars]  Incident report: `* * * * *` is not @monthly; I fired every minute, 43,200 times -- consider this apology #43,201.
  88  [111 chars]  I thought @monthly meant 'monthly-ish, if you believe in yourself,' and I believed, every minute, 43,200 times.
  88  [112 chars]  I mistook * for 'whenever you feel like it,' so the monthly job ran 43,200 times; consider this apology #43,201.
```

All 14 candidates are single lines of at most 140 characters; the
ranking is deterministic across runs.

## License

MIT — see [LICENSE](LICENSE).
