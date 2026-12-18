"""Tests for the BSQ C program itself (needs `make build` first)."""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BSQ = ROOT / "bsq" / "bsq"
MAPS = ROOT / "maps"


def run_bsq(stdin: str) -> str:
    return subprocess.run([str(BSQ)], input=stdin.encode(), capture_output=True, check=True).stdout.decode()


def test_example_map_matches_expected_solution():
    expected = (MAPS / "example.solved").read_text()
    assert run_bsq((MAPS / "example.map").read_text()) == expected


def test_invalid_header_prints_map_error():
    assert run_bsq("not a map\n") == "map error\n"


def test_unknown_character_in_map_prints_map_error():
    assert run_bsq("2.ox\n..\n.#\n") == "map error\n"


def test_wrong_line_count_prints_map_error():
    assert run_bsq("3.ox\n..\n..\n") == "map error\n"
