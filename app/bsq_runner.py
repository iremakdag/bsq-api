"""Runs the BSQ C program and generates random maps.

The C code in bsq/ is not changed: Python only feeds a map to its standard input
and reads the solved map from its standard output.
"""

import random
import subprocess
import time
from dataclasses import dataclass


class InvalidMapError(Exception):
    """The map was rejected by BSQ ("map error")."""


class BsqTimeoutError(Exception):
    """BSQ did not finish within the time limit."""


class BsqCrashError(Exception):
    """BSQ exited with an error code (e.g. crashed)."""


@dataclass
class Solution:
    lines: int
    cols: int
    square_size: int
    solved_map: str
    duration_ms: float


def solve_map(map_text: str, bsq_bin: str, timeout_s: float) -> Solution:
    started = time.perf_counter()
    try:
        result = subprocess.run(
            [bsq_bin],  # no file argument -> BSQ reads the map from standard input
            input=map_text.encode(),
            capture_output=True,
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise BsqTimeoutError(f"bsq took longer than {timeout_s}s") from exc

    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    output = result.stdout.decode(errors="replace")

    if result.returncode != 0:
        raise BsqCrashError(f"bsq exited with code {result.returncode}")
    if output == "map error\n":
        raise InvalidMapError("bsq rejected the map")

    header = map_text.split("\n", 1)[0]
    full_char = header[-1]
    rows = output.rstrip("\n").split("\n")
    return Solution(
        lines=len(rows),
        cols=len(rows[0]),
        square_size=sum(1 for row in rows if full_char in row),
        solved_map=output,
        duration_ms=duration_ms,
    )


def generate_map(lines: int, cols: int, density: float, seed: int | None = None) -> str:
    """Random map in BSQ format, like the generator script given with the 42 subject."""
    rng = random.Random(seed)
    rows = ["".join("o" if rng.random() < density else "." for _ in range(cols)) for _ in range(lines)]
    return f"{lines}.ox\n" + "\n".join(rows) + "\n"
