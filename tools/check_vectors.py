#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
"""Check the test vectors against an independent reading of the specification.

    python3 tools/check_vectors.py

Uses only the standard library. The rules below are written from SPEC.md and do
not share code with any client library, so that a mistake in one is not repeated
in the other.
"""

from __future__ import annotations

import json
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLUMNS = "ABCDEFGHIJK"
LETTERS = {
    "start": "S",
    "move": "P",
    "end": "E",
    "left": "L",
    "right": "R",
    "match": "M",
    "foot": "F",
}
CHUNK = 20

# SPEC.md section 4.1, transcribed literally.
HOLD = r"[SPELRMF](?:0|[1-9][0-9]{0,2})"
FRAME = re.compile(rf"(?:~([A-Z](?:,[A-Z])*)\*)?l#({HOLD}(?:,{HOLD})*)?#")

errors: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def load(name: str) -> dict:
    return json.loads((ROOT / "vectors" / f"{name}.json").read_text("utf-8"))


def walk(rows: int) -> list[str]:
    """Follow the strip hold by hold, without using the index formula."""
    strip, row, step = [], 1, 1
    for column in COLUMNS:
        for _ in range(rows):
            strip.append(f"{column}{row}")
            row += step
        row -= step  # the next column starts at the height where this one ended
        step = -step
    return strip


def parse(frame: str, strip: list[str]) -> tuple[list[str], list[dict]] | None:
    match = FRAME.fullmatch(frame)
    if match is None:
        return None
    flags = match[1].split(",") if match[1] else []
    names = {letter: name for name, letter in LETTERS.items()}
    holds = []
    for token in match[2].split(",") if match[2] else []:
        index = int(token[1:])
        if index >= len(strip):
            return None
        holds.append({"position": strip[index], "type": names[token[0]]})
    if len({hold["position"] for hold in holds}) != len(holds):
        return None
    return flags, holds


def check_addressing(strips: dict[str, list[str]]) -> None:
    data = load("addressing")
    check(set(data["grids"]) == set(strips), "addressing: unexpected set of grids")
    for name, strip in strips.items():
        grid = data["grids"][name]
        check(grid["positions"] == strip, f"addressing/{name}: wrong positions")
        check(grid["columns"] == len(COLUMNS), f"addressing/{name}: wrong columns")
        check(grid["rows"] * len(COLUMNS) == len(strip), f"addressing/{name}: wrong rows")
    for case in data["invalid_positions"]:
        check(case["position"] not in strips[case["grid"]], f"addressing: {case} is valid")
    for case in data["invalid_indices"]:
        size = len(strips[case["grid"]])
        check(not 0 <= case["index"] < size, f"addressing: {case} is valid")


def check_encoding(strips: dict[str, list[str]]) -> None:
    data = load("encoding")
    for case in data["valid"]:
        where, strip, frame = f"encoding/{case['id']}", strips[case["grid"]], case["frame"]
        parsed = parse(frame, strip)
        check(parsed is not None, f"{where}: the frame does not match the grammar")
        if parsed is None:
            continue
        flags, holds = parsed
        check(flags == case["flags"], f"{where}: wrong flags")
        order = [strip.index(hold["position"]) for hold in holds]
        check(order == sorted(order), f"{where}: the frame is not in ascending order")

        def key(hold: dict) -> tuple[str, str]:
            return hold["position"], hold["type"]

        same = sorted(holds, key=key) == sorted(case["holds"], key=key)
        check(same, f"{where}: the frame lists other holds")
        check("".join(case["chunks"]) == frame, f"{where}: the chunks do not add up")
        full = all(len(chunk) == CHUNK for chunk in case["chunks"][:-1])
        check(full and 0 < len(case["chunks"][-1]) <= CHUNK, f"{where}: wrong chunk sizes")
    for case in data["invalid"]:
        positions = [hold["position"] for hold in case["holds"]]
        fine = (
            len(set(positions)) == len(positions)
            and all(position in strips[case["grid"]] for position in positions)
            and all(re.fullmatch("[A-Z]", flag) for flag in case["flags"])
        )
        check(not fine, f"encoding/{case['id']}: this input is valid")


def check_parsing(strips: dict[str, list[str]]) -> None:
    data = load("parsing")
    for case in data["valid"]:
        expected = (case["flags"], case["holds"])
        actual = parse(case["frame"], strips[case["grid"]])
        check(actual == expected, f"parsing/{case['id']}: expected {expected}, got {actual}")
    for case in data["malformed"]:
        actual = parse(case["frame"], strips[case["grid"]])
        check(actual is None, f"parsing/{case['id']}: this frame is valid")


def check_pacing() -> None:
    data = load("pacing")
    parameters = data["parameters"]
    for case in data["cases"]:
        ready = Fraction(0)
        for number, frame in enumerate(case["frames"]):
            start = max(Fraction(frame["at_ms"]), ready)
            interval = Fraction(1000 * frame["chunks"], parameters["chunks_per_second"])
            if frame["chunks"] > parameters["burst_chunks"]:
                interval = max(interval, Fraction(parameters["oversize_interval_ms"]))
            ready = start + interval
            wrong = abs(float(start) - frame["start_ms"]) > data["tolerance_ms"]
            check(not wrong, f"pacing/{case['id']}[{number}]: expected {float(start):.3f}")


def check_ids() -> None:
    for name, groups in {
        "encoding": ("valid", "invalid"),
        "parsing": ("valid", "malformed"),
        "pacing": ("cases",),
    }.items():
        data = load(name)
        for group in groups:
            ids = [case["id"] for case in data[group]]
            check(len(set(ids)) == len(ids), f"{name}/{group}: duplicate id")


def check_versions() -> None:
    spec = (ROOT / "SPEC.md").read_text("utf-8")
    match = re.search(r"\| \*\*Version\*\* \| (\S+) \|", spec)
    if match is None:
        errors.append("SPEC.md: no version found")
        return
    version = match[1]
    for name in ("addressing", "encoding", "parsing", "pacing"):
        check(load(name)["spec_version"] == version, f"{name}: spec_version is not {version}")
    citation = (ROOT / "CITATION.cff").read_text("utf-8")
    check(f"\nversion: {version}\n" in citation, f"CITATION.cff: version is not {version}")
    changelog = (ROOT / "CHANGELOG.md").read_text("utf-8")
    check(f"## [{version}]" in changelog, f"CHANGELOG.md: no entry for {version}")


def main() -> int:
    strips = {"standard": walk(18), "mini": walk(12)}
    check_addressing(strips)
    check_encoding(strips)
    check_parsing(strips)
    check_pacing()
    check_ids()
    check_versions()
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if not errors:
        print("All vectors are consistent with the specification.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
