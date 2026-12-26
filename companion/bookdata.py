"""One source of truth for the book's numbers.

    from bookdata import constant, publish, read, write_output

    g = constant("standard_gravity")                  # data/constants.yml
    publish("ch03", {"damping_time": {...}})          # -> companion/ch03/expected/handover.json
    t = read("ch03", "damping_time")                  # another chapter, by name
    write_output(__file__, "a_response", lines)       # -> companion/chNN/expected/a_response.txt

A quantity has ONE owner chapter; the others read it by name, so a corrected value
reaches every reader at the next run. Each record has six fields:

    value, unit, note, tag, source, retrieved

`tag` says where the value comes from, and `source` which document or program:
    data      read from an evaluated data library or a measurement
    document  read from a reference that was actually OPENED (recalled = assumed)
    assumed   chosen for teaching
    computed  computed by this book. A result computed from an assumed input is
              never turned into `data` or `document` later.

A key names the quantity and its basis ("yield_per_target_mass"), never a value that
may change ("yield_50uA"). tools/check_handover.py checks all of this.
"""
from __future__ import annotations

import json
import os

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CONSTANTS = os.path.join(ROOT, "data", "constants.yml")
FIELDS = ("value", "unit", "note", "tag", "source", "retrieved")
TAGS = ("data", "document", "assumed", "computed")
MAX_COLUMNS = 78             # wider program output wraps on the printed page


def problems(record: dict) -> list[str]:
    """What is wrong with one record (an empty list = nothing). `unit` may be empty
    for a pure number, but the field must be there."""
    out = [f"no `{f}`" for f in FIELDS if f not in record]
    out += [f"`{f}` is empty" for f in ("value", "note", "source", "retrieved")
            if f in record and record[f] in (None, "")]
    if "tag" in record and record["tag"] not in TAGS:
        out.append(f"tag must be one of {', '.join(TAGS)}")
    return out


def load_constants() -> dict:
    if not os.path.exists(CONSTANTS):
        return {}
    with open(CONSTANTS, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def constant(name: str) -> float:
    return load_constants()[name]["value"]


def handover_path(chapter: str) -> str:
    return os.path.join(HERE, chapter, "expected", "handover.json")


def publish(chapter: str, records: dict) -> None:
    for name, record in records.items():
        if problems(record):
            raise ValueError(f"{chapter}.{name}: {'; '.join(problems(record))}")
    os.makedirs(os.path.dirname(handover_path(chapter)), exist_ok=True)
    with open(handover_path(chapter), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(records, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def read(chapter: str, name: str) -> float:
    with open(handover_path(chapter), encoding="utf-8") as fh:
        return json.load(fh)[name]["value"]


def write_output(program: str, name: str, lines: list[str]) -> None:
    """Print the lines and keep them as expected/<name>.txt beside the program."""
    wide = [s for s in lines if len(s) > MAX_COLUMNS]
    if wide:
        raise ValueError(f"{name}: {len(wide)} line(s) over {MAX_COLUMNS} columns")
    folder = os.path.join(os.path.dirname(os.path.abspath(program)), "expected")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
