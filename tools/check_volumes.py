#!/usr/bin/env python3
"""Which built volumes in _volumes/ are older than what they contain?

    python tools/check_volumes.py

A chapter corrected after its volume was built leaves a PDF that still prints the
mistake, opens normally and passes every other check. A report: exit code 0 always.
"""
from __future__ import annotations

import glob
import os
import sys
import time

import booklib
import build_volume


def newest(paths: list[str]) -> str | None:
    return max((p for p in paths if os.path.exists(p)), key=os.path.getmtime, default=None)


def main() -> int:
    booklib.utf8_console()
    outline = booklib.load_outline()
    if not outline.get("volumes"):
        print("check_volumes: no `volumes:` in outline/chapters.yml; nothing to check")
        return 0
    ranges, appendix_volume = build_volume.volume_ranges(outline)
    if appendix_volume is not None:
        ranges.setdefault(appendix_volume, (1, 0))      # a volume of appendices only
    shared = newest(glob.glob(os.path.join(booklib.ROOT, "theme", "*")) +
                    [os.path.join(booklib.ROOT, "_quarto.yml")])
    stale = 0
    for v, (first, last) in sorted(ranges.items()):
        holds = f"chapters {first}-{last}" if last else "appendices"
        built = newest(glob.glob(os.path.join(booklib.ROOT, "_volumes", f"*-vol{v}.pdf")))
        if not built:
            print(f"volume {v:2d} ({holds}): not built")
            continue
        sources = []
        for ch in booklib.chapters(outline):
            if first <= int(ch["n"]) <= last:
                sources += booklib.chapter_files(ch)
                for pattern in ("*.tex", "data/*"):
                    folder, name = os.path.split(pattern)
                    sources += glob.glob(os.path.join(booklib.ROOT, "diagrams", folder,
                                                      f"ch{int(ch['n']):02d}-{name}"))
        if v == appendix_volume:
            sources += booklib.appendix_files(outline)
        when = os.path.getmtime(built)
        source = newest(sources)
        state = "up to date"
        if source and os.path.getmtime(source) > when:
            state, stale = f"STALE: {booklib.rel(source)} is newer", stale + 1
        elif shared and os.path.getmtime(shared) > when:
            state = f"older than a shared file ({booklib.rel(shared)})"
        print(f"volume {v:2d} ({holds}), built "
              f"{time.strftime('%Y-%m-%d %H:%M', time.localtime(when))}: {state}")
    print(f"\ncheck_volumes: {len(ranges)} volume(s), {stale} stale")
    return 0


if __name__ == "__main__":
    sys.exit(main())
