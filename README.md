# Word Frequency Sprint

[![make.fun word-frequency bounty](https://make.fun/badge/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae.svg)](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)
[![rank](https://make.fun/badge/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae/YUYU276/word-frequency-sprint/rank.svg)](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae/leaderboard)
[![reward](https://make.fun/badge/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae/YUYU276/word-frequency-sprint/reward.svg)](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)

A stand-alone Python 3.13 counter for the [make.fun Word Frequency Sprint](https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae). No packages or network at run time.

## Run

    python3.13 main.py

The published rules override the listing's mention of stdin. The judge supplies one `/input/<id>.in`; the answer goes to `/output/<id>.out`. The output directory must already exist. This example uses local directories instead:

    mkdir -p input output
    printf "Rain, rain; go away. GO!" > input/demo.in
    python3.13 main.py input output
    cat output/demo.out

Expected: `go 2`, `rain 2`, `away 1`, one per line. Non-ASCII characters, digits, apostrophes, hyphens, and all other nonletters are separators. An empty/all-separator input creates a zero-byte answer.

## How it works

- A 256-byte table maps every ASCII letter to its lowercase spelling and everything else to space. No Unicode case folding.
- A block ends at a proven separator, even when the next word is very long. Small splits reuse memory; `Counter.update` counts each block in the same dictionary. A possible single-word document gets a fast path only after checking all remaining bytes as complete words and separators.
- Sort short dictionaries directly. For larger ones, the 100th largest frequency from a subset of at most 1,024 keys is a *lower bound* on the true cutoff. Discard only strictly smaller counts; select the exact 100 smallest `(-count, word)` pairs from everything left. A late high-frequency word or a 100th-place tie is never dropped.

## Reproduce the checks

    python3.13 -B -m unittest discover -s tests -v
    python3.13 -B tools/bench.py /path/to/unpacked-public-kit/examples --rounds 9

The [public kit](https://make.fun/c/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae/kit) supplies three inputs and three reference outputs; the benchmark compares every run byte-for-byte to those files. Our seven test groups also include an independent byte scanner, 1,550 seeded differential texts, very long words, all byte values, and 130,000 distinct tied words. The actual default `/input` and `/output` paths passed all three public examples twice with different hash seeds and stdin closed.

Local Linux x86-64 / CPython 3.13.5, cold child CPU including interpreter start, median of nine measured runs after one warm-up for each program and input. The order is shuffled with a fixed seed each round. Both baselines sort all distinct terms, using whole-file byte translation + split or a lowercase ASCII regex.

| Public case | Bytes | Solver | Bulk | Regex |
|---|---:|---:|---:|---:|
| ex1-brief | 127 | 16.017 ms | 15.267 ms | 18.723 ms |
| p1-practice | 8,000,051 | 170.965 ms | 275.289 ms | 362.063 ms |
| p2-edges | 1,000,052 | 32.653 ms | 41.924 ms | 65.118 ms |

These are local practice timings, not the platform's net timing heat or a hidden-test ranking. The [requirements](https://make.fun/api/competitions/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae/requirements) list a 0.40 USDC entry fee and a 2026-12-13 23:00 UTC entries deadline. This repository contains source and tests, not a paid or submitted entry.
