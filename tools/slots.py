"""Slot locks and isolated render folders, so that many writers can work at once.

`slot(kind, count)` gives one of `count` places and waits while all are taken. A lock
whose process no longer runs is cleared. `render(...)` copies the sources into the
folder of a slot and runs tools/draft.py there: renders share nothing, so several can
run side by side. The PDF and the log come back to _drafts/ of the project.
"""
from __future__ import annotations

import contextlib
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# One pool per project folder: two books on one computer do not take each other's places.
POOL = os.environ.get("BOOK_POOL") or os.path.join(
    tempfile.gettempdir(), "book-render-" + hashlib.sha1(os.path.normcase(ROOT).encode()).hexdigest()[:8])
_CPU = os.cpu_count() or 4
# Places at the same time. Lower them (BOOK_RENDERS, BOOK_FIGURES) when another book is being
# built on the same computer; a render takes one core and 1 to 2 GB of memory.
RENDERS = int(os.environ.get("BOOK_RENDERS") or max(1, min(4, _CPU // 4)))
FIGURES = int(os.environ.get("BOOK_FIGURES") or max(1, min(6, _CPU // 2)))
SKIP_DIRS = ["_draft", "_drafts", "_book", "_volumes", ".quarto", ".pytest_cache", "__pycache__",
             "app", "_app", "docs", "templates", ".tools"]


def alive(pid: int) -> bool:
    if os.name != "nt":
        try:
            os.kill(pid, 0)
            return True
        except ProcessLookupError:
            return False
        except OSError:
            return True
    import ctypes
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, pid)
    if not h:
        return k.GetLastError() == 5          # access denied: it exists
    code = ctypes.c_ulong()
    k.GetExitCodeProcess(h, ctypes.byref(code))
    k.CloseHandle(h)
    return code.value == 259


def _take(path: str) -> bool:
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except (FileExistsError, PermissionError):
        try:
            text = open(path, encoding="utf-8").read().split()
            old = time.time() - os.path.getmtime(path)
            if (text and not alive(int(text[0]))) or (not text and old > 30):
                os.remove(path)
        except (OSError, ValueError):
            pass
        return False
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)
    return True


def _release(path: str) -> None:
    """Remove our own lock. On Windows a waiting process that is reading the file blocks
    the removal for a moment; giving up at once left the lock behind for good."""
    for _ in range(200):
        try:
            return os.remove(path)
        except FileNotFoundError:
            return
        except OSError:
            time.sleep(0.05)
    print(f"slots: could not release {path}", flush=True)


@contextlib.contextmanager
def slot(kind: str, count: int, wait: float = 3600):
    os.makedirs(POOL, exist_ok=True)
    start, told = time.time(), False
    while True:
        for i in range(count):
            path = os.path.join(POOL, f"{kind}-{i}.lock")
            if _take(path):
                try:
                    yield i
                finally:
                    _release(path)
                return
        if time.time() - start > wait:
            sys.exit(f"slots: waited {wait:.0f} s for a free '{kind}' place")
        if not told:
            print(f"slots: all {count} '{kind}' places are taken; waiting", flush=True)
            told = True
        time.sleep(1.0)


def render(args: list[str], name: str) -> int:
    with slot("render", RENDERS) as i:
        home = os.path.join(POOL, f"work-{i}")
        os.makedirs(home, exist_ok=True)
        if os.name == "nt":
            r = subprocess.run(["robocopy", ROOT, home, "/MIR", "/XD", *SKIP_DIRS, "/XF", ".render.lock", "*.log", "*.aux",
                                "sed??????", "*.tmp",      # files that other writers are deleting
                                "/R:3", "/W:1", "/NFL", "/NDL", "/NJH", "/NJS", "/NP", "/MT:4"],
                               capture_output=True)
            if r.returncode >= 8:
                print("slots: copying the sources failed", r.stdout.decode(errors="replace")[-800:])
                return 1
        else:
            subprocess.run(["rsync", "-a", "--delete", *[f"--exclude=/{d}" for d in SKIP_DIRS],
                            ROOT + "/", home + "/"], check=True)
        for d in ("_draft", "_drafts"):
            shutil.rmtree(os.path.join(home, d), ignore_errors=True)
        env = dict(os.environ, BOOK_SLOT=str(i), BOOK_POOL=POOL, PYTHONIOENCODING="utf-8")
        code = subprocess.run([sys.executable, "tools/draft.py", *args], cwd=home, env=env).returncode
        os.makedirs(os.path.join(ROOT, "_drafts"), exist_ok=True)
        for ext in (".pdf", ".log"):
            src = os.path.join(home, "_drafts", name + ext)
            if code == 0 and os.path.exists(src):
                shutil.copyfile(src, os.path.join(ROOT, "_drafts", name + ext))
        return code
