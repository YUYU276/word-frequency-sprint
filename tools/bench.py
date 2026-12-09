"""Run the public kit examples (fresh child processes; Linux/macOS, no network)."""
import argparse
import hashlib
import os
from pathlib import Path
import random
import resource
import shutil
import statistics
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1]


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("examples", type=Path, help="the official kit's examples directory")
    p.add_argument("--rounds", type=int, default=7)
    a = p.parse_args()
    if a.rounds < 1: p.error("rounds must be positive")
    cases = sorted((a.examples / "input").glob("*.in"))
    if not cases: p.error("no examples/input/*.in found")
    for case in cases:
        expected = (a.examples / "reference" / (case.stem + ".out")).read_bytes()
        sample = {"solver": [], "bulk": [], "regex": []}
        with tempfile.TemporaryDirectory() as td:
            inp, out = Path(td)/"in", Path(td)/"out"
            inp.mkdir(); out.mkdir()
            shutil.copyfile(case, inp/case.name)
            for round_no in range(a.rounds + 1):
                order = list(sample)
                random.Random(111 + round_no).shuffle(order)
                for key in order:
                    answer = out/(case.stem+".out")
                    answer.unlink(missing_ok=True)
                    if key == "solver":
                        args = [str(BASE / "main.py"), str(inp), str(out)]
                    else:
                        args = [str(BASE/"tools"/"baseline.py"), str(inp), str(out), key]
                    start = child_cpu()
                    command = subprocess.run([sys.executable, "-B", *args], check=True,
                                             stdin=subprocess.DEVNULL, capture_output=True,
                                             env={**os.environ, "PYTHONHASHSEED": str(71+round_no)})
                    elapsed = 1e3 * (child_cpu() - start)
                    if command.stdout or command.stderr or answer.read_bytes() != expected:
                        raise SystemExit(f"public case {case.stem} failed: {key}")
                    if round_no:
                        sample[key].append(elapsed)
        print(case.stem, f"bytes={case.stat().st_size}",
              f"sha256={hashlib.sha256(expected).hexdigest()}",
              *(f"{k}_cpu_median_ms={statistics.median(ts):.3f}" for k,ts in sample.items()),
              flush=True)


if __name__ == "__main__":
    main()
