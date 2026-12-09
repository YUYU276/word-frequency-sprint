"""An ASCII top-100 word counter for CPython 3.13."""
import os
import sys
from collections import Counter
from heapq import nsmallest
from itertools import islice

# Applying this table cannot manufacture an ASCII letter from a non-ASCII byte.
FOLD = bytes(
    (b | 32) if 65 <= b <= 90 or 97 <= b <= 122 else 32
    for b in range(256)
)
BLOCK = 8192
LIMIT = 100


def _counts(raw):
    text = raw.translate(FOLD).decode("ascii")
    size = len(text)
    counts = Counter()
    start = 0
    first_nonempty = True
    while start + BLOCK < size:
        end = text.find(" ", start + BLOCK)
        if end < 0:
            break
        counts.update(text[start:end].split())
        start = end + 1
        # A homogeneous opening can signal a single-word document. Verify the
        # entire remainder; a substring (or two touching hits) is not a word.
        if first_nonempty and counts:
            first_nonempty = False
            if len(counts) == 1 and size - start > 4 * BLOCK:
                word = next(iter(counts))
                tail = text[start:].replace(word, "#")
                hits = tail.count("#")
                if hits + tail.count(" ") == len(tail) and "##" not in tail:
                    counts[word] += hits
                    return counts
                del tail
    counts.update(text[start:].split())
    return counts


def solve(raw):
    counts = _counts(raw)
    if len(counts) <= LIMIT:
        ranked = sorted((-n, word) for word, n in counts.items())
    else:
        # The 100th largest count in a subset is a safe lower bound on the
        # global 100th count. Keep ties at the bound, then select exactly.
        floor = sorted(islice(counts.values(), 1024), reverse=True)[LIMIT - 1]
        ranked = nsmallest(
            LIMIT, ((-n, word) for word, n in counts.items() if n >= floor)
        )
    return "".join(f"{word} {-neg}\n" for neg, word in ranked).encode("ascii")


def run(input_dir="/input", output_dir="/output"):
    for name in os.listdir(input_dir):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(input_dir, name), "rb") as src:
            answer = solve(src.read())
        with open(os.path.join(output_dir, name[:-3] + ".out"), "wb") as dst:
            dst.write(answer)


if __name__ == "__main__":
    if len(sys.argv) not in (1, 3):
        raise SystemExit("usage: python3.13 main.py [INPUT_DIR OUTPUT_DIR]")
    run(*sys.argv[1:])
