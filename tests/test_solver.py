"""Independent byte scanner; run: python3.13 -m unittest discover -s tests."""
from collections import defaultdict
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from main import BLOCK, solve


def reference(data):
    # No translation table, splitting, Counter, heap, or sampled threshold.
    counts = defaultdict(int)
    word = bytearray()
    for x in data + b"\0":
        if 65 <= x <= 90:
            word.append(x + 32)
        elif 97 <= x <= 122:
            word.append(x)
        elif word:
            counts[bytes(word)] += 1
            word.clear()
    rows = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:100]
    return b"".join(k + b" " + str(n).encode() + b"\n" for k, n in rows)


def codeword(number):
    letters = bytearray(b"w")
    for _ in range(4):
        letters.append(97 + number % 26)
        number //= 26
    return bytes(letters)


class Words(unittest.TestCase):
    def equal(self, data):
        self.assertEqual(solve(data), reference(data))

    def test_explicit(self):
        self.assertEqual(solve(b"b,B;a#ba AB ab A"), b"a 2\nab 2\nb 2\nba 1\n")
        self.assertEqual(solve(b""), b"")
        self.assertEqual(solve(b"\x00\x01 \xff99!"), b"")
        self.assertEqual(solve(b"A a A"), b"a 3\n")

    def test_bytes_and_utf8(self):
        self.equal(bytes(range(256)) + bytes(range(255, -1, -1)))
        self.equal("İstanbul K œ Café Straße ı_A ΩA’B a-b\r\nßĲİ中ǰ🙂fi".encode())

    def test_differential_fuzz(self):
        rng = random.Random(912113)
        bag = list(range(256)) + list(b"aaaBbBAaWw____TheEnd-" * 25)
        for i in range(1400):
            self.equal(bytes(rng.choices(bag, k=rng.randrange(0, 2500))))
        vocab = [codeword(i) for i in range(280)]
        seps = [b" ", b"\x00", b"-", b"\r\n", b"\xff", "é".encode()]
        for _ in range(150):
            self.equal(b"".join(rng.choice(seps) + rng.choice(vocab).upper()
                                for _ in range(rng.randrange(60, 1200))))

    def test_lexical_cutoffs(self):
        vocab = [codeword(i) for i in range(130_000)]
        # 130,000 tied unique words in reverse order, plus a late hot word.
        self.equal(b"|".join(reversed(vocab)) + b"!" + b"A!" * 2345)
        rng = random.Random(219)
        terms = sum(([w] * 6 for w in vocab[:85]), [])
        terms += sum(([w] * 4 for w in vocab[85:345]), [])
        terms += vocab[345:1290]
        rng.shuffle(terms)
        self.equal(b" ".join(terms))
        self.equal(b"!".join(vocab[:99])); self.equal(b"!".join(vocab[:100]))
        self.equal(b"!".join(vocab[:101]))

    def test_long_tokens_and_blocks(self):
        for n in (BLOCK - 1, BLOCK, BLOCK + 1, 70001):
            self.equal(b"a" * n + b" Z" + b"x" * 15000 + b"b")
            self.equal(b"!" * n + b"Last")
        self.equal(b"a" * 600_000)
        self.equal(b"x" * 20000 + b"!" * 50000 + b"\xf0\x9f\x99\x82" * 8000
                   + b"9" * 50000 + b"A" * 20000)

    def test_single_word_probe_is_exact(self):
        data = b"Foo\x99fOO!" * 9700
        for suffix in (b"", b"fo", b"FOOFOO", b"BARfoo", b"fooXfoo", b"Alpha",
                       b"####", b"f\xffoo", b" FoO"):
            self.equal(data + suffix)
        self.equal(b"_" * 100000 + b"FirstWord")
        self.equal(b" " * 9000 + b"a " * 55000 + b"a")
        self.equal(b"a " * 6000 + b"bc " * 20000)

    def test_file_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            inp, out = (Path(tmp) / p for p in ("in", "out"))
            inp.mkdir(); out.mkdir()
            (inp/"not-a-case.txt").write_bytes(b"ignored")
            cases = {"arbitrary-key": b"Hello,world!HELLO", "other": b"z"*9000,
                     "empty": b""}
            for name, data in cases.items(): (inp/(name+".in")).write_bytes(data)
            for seed in ("2", "77"):
                cp = subprocess.run([sys.executable, str(BASE/"main.py"), str(inp), str(out)],
                                    check=True, stdin=subprocess.DEVNULL, capture_output=True,
                                    env={**os.environ, "PYTHONHASHSEED": seed})
                self.assertEqual(cp.stdout + cp.stderr, b"")
                self.assertEqual(sorted(p.name for p in out.iterdir()),
                                 sorted(n+".out" for n in cases))
                for name,data in cases.items():
                    self.assertEqual((out/(name+".out")).read_bytes(), reference(data))


if __name__ == "__main__":
    unittest.main()
