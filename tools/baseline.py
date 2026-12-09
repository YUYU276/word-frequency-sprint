"""Independently simple local timing comparators; not competition entry points."""
from collections import Counter
import os
import sys


def baseline(raw, method):
    if method == "regex":
        import re
        words = re.findall(rb"[a-z]+", raw.lower())
    elif method == "bulk":
        table = bytearray(b" " * 256)
        for code in range(97, 123):
            table[code] = table[code - 32] = code
        words = raw.translate(table).split()
    else:
        raise ValueError(method)
    freq = Counter(words)
    result = sorted(freq.items(), key=lambda pair: (-pair[1], pair[0]))[:100]
    return b"".join(w + b" " + str(n).encode() + b"\n" for w,n in result)


if __name__ == "__main__":
    source, dest, method = sys.argv[1:]
    for name in os.listdir(source):
        if name.endswith(".in"):
            with open(os.path.join(source, name), "rb") as f:
                raw = f.read()
            with open(os.path.join(dest, name[:-3] + ".out"), "wb") as f:
                f.write(baseline(raw, method))
