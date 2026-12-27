#!/usr/bin/env python3
"""Build the Windows app edition: an offline study guide, ready for the Microsoft Store.

    python tools/build_app.py            # _book/ (the website) -> _app/
    python tools/build_app.py --no-test  # do not open every page in the finished app

It needs the website in _book/ (tools/build_all.py, or `quarto render --to html`),
Windows with Developer Mode on, the .NET SDK and the Visual C++ build tools.
Settings: app/app.yml. Publishing: docs/WINDOWS-APP.md.

  _app/run/                    the app, unpacked; a UWP app starts only when installed
  _app/<exe>_<version>.msix    the package to upload in Partner Center
  _app/shots/                  a picture of the top of every page, from the test

Steps: copy the website and make it work without internet (MathJax and the fonts go
into the app); compile the window (app/shell, a sandboxed UWP app); draw the icons; pack; then open every
page in the finished app and fail if one asks for the internet, loses an equation or
a picture, or does not show the Persian font.
"""
from __future__ import annotations

import argparse
import base64
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
from xml.sax.saxutils import escape

import yaml

import booklib

ROOT = booklib.ROOT
BOOK = os.path.join(ROOT, "_book")
APP = os.path.join(ROOT, "app")
OUT = os.path.join(ROOT, "_app")
RUN = os.path.join(OUT, "run")
CONTENT = os.path.join(RUN, "content")
CACHE = os.path.join(ROOT, ".tools", "mathjax")

# Pinned, with the checksums the npm registry publishes. Change both together.
MATHJAX = "4.1.3"
PACKAGES = {
    "mathjax": (
        f"https://registry.npmjs.org/mathjax/-/mathjax-{MATHJAX}.tgz",
        "BN/8Pkgn7G1pIDYJqd9md+JHsE/jydSYbyOZnSdSA0WziuVO8mRxdYiWFumkVVly/8U+hm9DpIIoWuvySverzw=="),
    "font": (
        f"https://registry.npmjs.org/@mathjax/mathjax-newcm-font/-/mathjax-newcm-font-{MATHJAX}.tgz",
        "gzAB3dFHilHX1l5x2xUqRL+1jDQt3Fyza1DkEMVXWC4E8SvsGdlgEza47HYi2WhVcgfkvf4zgUGzuhbq3Pjlew=="),
}
# Other editions of the book that may lie in _book/: not part of the app.
NOT_CONTENT = shutil.ignore_patterns("*.pdf", "*.epub", "*.tif", "*-kindle-cover.jpg", "kindle-preview", "*.map")


def fail(message: str) -> None:
    sys.exit(f"build_app: {message}")


# ---- settings -----------------------------------------------------------------

def settings(raw: dict, book_title: str) -> dict:
    """app/app.yml, checked against the rules of the Store."""
    cfg = {k: str(v or "").strip() for k, v in raw.items()}
    cfg["name"] = cfg.get("name") or book_title
    errors = []
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", cfg.get("version", ""))
    if not m or int(m[1]) == 0 or any(int(g) > 65535 for g in m.groups()):
        errors.append('version: three numbers up to 65535, the first not 0, e.g. "1.0.0"')
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{0,49}", cfg.get("exe", "")):
        errors.append("exe: Latin letters and digits only")
    if not re.fullmatch(r"[A-Za-z0-9.-]{3,50}", cfg.get("identity_name", "")):
        errors.append("identity_name: 3-50 Latin letters, digits, dots, hyphens")
    if not cfg.get("publisher", "").startswith("CN="):
        errors.append("publisher: starts with CN=")
    for key in ("description", "publisher_display_name"):
        if not cfg.get(key):
            errors.append(f"{key}: is empty")
    for key in ("background", "accent"):
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", cfg.get(key, "")):
            errors.append(f'{key}: a colour such as "#0B1F3A"')
    if errors:
        fail("app/app.yml:\n  " + "\n  ".join(errors))
    return cfg


def placeholders(cfg: dict) -> list[str]:
    return [k for k, sign in (("identity_name", "00000Publisher"), ("publisher", "00000000-0000"),
                              ("publisher_display_name", "PUBLISHER NAME")) if sign in cfg[k]]


# ---- the pages ----------------------------------------------------------------

class Page(HTMLParser):
    """Title, sections and addresses of one page of the website."""

    def __init__(self, text: str) -> None:
        super().__init__(convert_charrefs=True)
        self.title, self.sections, self.menu = "", [], []
        self.loads, self.links, self.ids = [], [], set()
        self._open: list[dict | None] = []
        self._head: dict | None = None
        self._skip = 0
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "section":
            level = re.search(r"\blevel(\d)", a.get("class", ""))
            s = {"id": a.get("id", ""), "level": int(level[1]) if level else 0, "title": ""}
            self._open.append(s)
            if s["id"] and s["level"]:
                self.sections.append(s)
        elif re.fullmatch("h[1-6]", tag):
            self._head = {"title": "", "is_page": "title" in a.get("class", "").split()}
        elif self._head is not None and tag == "span" and (self._skip or "header-section-number" in a.get("class", "")
                                                           or "chapter-number" in a.get("class", "")):
            self._skip += 1
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
            if "sidebar-link" in a.get("class", ""):
                self.menu.append(a["href"])
        if tag == "link" and re.search("stylesheet|icon|preload", a.get("rel", "")) and a.get("href"):
            self.loads.append(a["href"])
        if tag in ("script", "img", "iframe", "video", "audio", "source", "embed") and a.get("src"):
            self.loads.append(a["src"])
        if tag == "object" and a.get("data"):
            self.loads.append(a["data"])

    def handle_endtag(self, tag):
        if tag == "section" and self._open:
            self._open.pop()
        elif self._head is not None and tag == "span" and self._skip:
            self._skip -= 1
        elif self._head is not None and re.fullmatch("h[1-6]", tag):
            text = " ".join(re.sub(r"\\[()]", "", self._head["title"]).split())
            if self._head["is_page"]:
                self.title = text
            elif self._open and self._open[-1] and not self._open[-1]["title"]:
                self._open[-1]["title"] = text
            self._head, self._skip = None, 0

    def handle_data(self, data):
        if self._head is not None and not self._skip:
            self._head["title"] += data


LESSON = re.compile(r"sec-ch\d+-[a-z]\d?-")


def study_sections(page: Page) -> list[dict]:
    """The parts a reader ticks off: every lesson (sec-chNN-<letter>-<name>, at any
    level) and every other level-2 section, except those that only group lessons."""
    out = []
    for i, s in enumerate(page.sections):
        inside = []
        for t in page.sections[i + 1:]:
            if t["level"] <= s["level"]:
                break
            inside.append(t)
        if any(LESSON.match(t["id"]) for t in inside):
            continue                    # a group: its lessons are ticked off one by one
        if LESSON.match(s["id"]) or s["level"] == 2:
            out.append(s)
    return [{"id": s["id"], "title": s["title"]} for s in out if s["title"]]


SCRIPT = r'<script[^>]*\bsrc="{}"[^>]*>\s*</script>'


def offline_html(html: str, depth: int) -> str:
    """One page of the website, with everything it took from the internet now local."""
    up = "../" * depth
    html = re.sub(SCRIPT.format(r'https?://[^"]*polyfill[^"]*'), "", html)
    html = re.sub(SCRIPT.format(r'https?://[^"]*mathjax[^"]*/(tex-[\w-]+\.js)[^"]*'),
                  lambda m: f'<script src="{up}mathjax/mathjax-offline.js"></script>\n'
                            f'<script defer src="{up}mathjax/{m[1]}"></script>', html, flags=re.I)
    study = (f'<link rel="stylesheet" href="{up}study/study.css">\n'
             f'<script src="{up}study/study-index.js"></script>\n<script src="{up}study/study.js"></script>\n')
    if "</head>" not in html:
        raise ValueError("no </head>")
    return html.replace("</head>", study + "</head>", 1)


def offline_css(css: str) -> str:
    """Drop web-font imports: study.css brings Vazirmatn, code uses a Windows font."""
    return re.sub(r'@import\s*(?:url\(\s*)?["\']?https?://[^"\')]*["\']?\s*\)?[^;]*;', "", css)


def page_name(rel: str, page: Page, html: str) -> str:
    """The name of a page in the study panel: «فصل ۲: …», «پیوست B: …»; the first page
    carries the book's title as its heading, so it takes its name from the menu."""
    title = page.title or (page.sections or [{"title": rel}])[0]["title"]
    if rel == "index.html":
        m = re.search(r'href="(?:\./)?index\.html"[^>]*>\s*<span class="menu-text">([^<]+)<', html)
        return m[1].strip() if m else title
    m = re.match(r"(chapters|appendices)/(\d\d|[A-Z])-", rel)
    if not m:
        return title
    if m[1] == "appendices":
        return f"پیوست {m[2]}: {title}"
    return "فصل " + str(int(m[2])).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")) + f": {title}"


def unresolved(html: str) -> list[str]:
    """References that still show their label («معادله eq-ch02-x»): Quarto puts the numbers
    in at the very end of a render, so an interrupted one leaves them in the pages."""
    return re.findall(r">\s*\??@?((?:sec|fig|tbl|eq|exm|exr)-(?:ch\d\d|app)[\w-]*)\s*<", html)


def is_remote(address: str) -> bool:
    return bool(re.match(r"(https?:)?//", address))


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def build_content(book_title: str, accent: str) -> int:
    shutil.copytree(BOOK, CONTENT, ignore=NOT_CONTENT)
    files = sorted(os.path.relpath(f, CONTENT).replace("\\", "/")
                   for f in glob.glob(os.path.join(CONTENT, "**", "*.html"), recursive=True))
    pages, names, problems, engines = {}, {}, [], set()
    for rel in files:
        path = os.path.join(CONTENT, rel)
        html = offline_html(read(path), rel.count("/"))
        write(path, html)
        pages[rel] = Page(html)
        names[rel] = page_name(rel, pages[rel], html)
        raw = unresolved(html)
        if raw:
            problems.append(f"{rel}: {len(raw)} references without a number, e.g. {raw[0]}")
        engines |= set(re.findall(r'src="[./]*mathjax/(tex-[\w-]+\.js)"', html))
    for path in glob.glob(os.path.join(CONTENT, "**", "*.css"), recursive=True):
        css = offline_css(read(path))
        write(path, css)
        if re.search(r'(@import\s*|url\(\s*)["\']?(https?:)?//', css):
            problems.append(f"{os.path.relpath(path, CONTENT)}: a stylesheet that loads from the internet")

    # the study layer and MathJax go in before the addresses are checked
    study = os.path.join(CONTENT, "study")
    shutil.copytree(os.path.join(APP, "web"), study, ignore=shutil.ignore_patterns("mathjax-offline.js"))
    write(os.path.join(study, "study.css"), f":root {{ --study-accent: {accent}; }}\n"
          + read(os.path.join(APP, "web", "study.css")))
    for font in ("Vazirmatn-Regular.ttf", "Vazirmatn-Bold.ttf", "OFL.txt"):
        shutil.copy2(os.path.join(ROOT, "fonts", font), study)
    if engines:
        add_mathjax(engines)

    menu = []
    for href in pages["index.html"].menu:
        rel = os.path.normpath(unquote(urlsplit(href).path)).replace("\\", "/")
        if rel in pages and rel not in menu:
            menu.append(rel)
    order = menu + [p for p in files if p not in menu]
    index = [{"href": p, "title": names[p],
              "sections": study_sections(pages[p])} for p in order]
    data = json.dumps({"title": book_title, "pages": index}, ensure_ascii=False)
    write(os.path.join(study, "study-index.js"), f"const BOOK = {data};\n")

    for rel, page in pages.items():
        folder = os.path.dirname(rel)
        for address in page.loads + page.links:
            loaded = address in page.loads
            if is_remote(address):
                if loaded:
                    problems.append(f"{rel}: loads {address} from the internet")
                continue
            part = urlsplit(address)
            if part.scheme or not (part.path or part.fragment):
                continue
            target = os.path.normpath(os.path.join(folder, unquote(part.path))).replace("\\", "/") if part.path else rel
            if not os.path.exists(os.path.join(CONTENT, target)):
                problems.append(f"{rel}: {address} is not in the app")
            elif part.fragment and target in pages and unquote(part.fragment) not in pages[target].ids:
                problems.append(f"{rel}: {address} points to a place that does not exist")
    if problems:
        fail("the website cannot go into an offline app yet:\n  " + "\n  ".join(sorted(set(problems))[:40]))
    count = sum(len(p["sections"]) for p in index)
    print(f"{len(files)} pages, {count} sections to study, equations: {', '.join(engines) or 'none'}")
    return len(files)


# ---- MathJax --------------------------------------------------------------------

def fetch(name: str) -> str:
    """The unpacked npm package, downloaded once into .tools/ and checked."""
    url, digest = PACKAGES[name]
    folder = os.path.join(CACHE, f"{name}-{MATHJAX}")
    if os.path.isdir(folder):
        return os.path.join(folder, "package")
    print(f"downloading {url}", flush=True)
    os.makedirs(CACHE, exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as answer:
        data = answer.read()
    if base64.b64encode(hashlib.sha512(data).digest()).decode() != digest:
        fail(f"{url}: the checksum is wrong; nothing was unpacked")
    archive = folder + ".tgz"
    with open(archive, "wb") as fh:
        fh.write(data)
    with tarfile.open(archive) as tar:
        tar.extractall(folder + ".part", filter="data")
    os.remove(archive)
    os.replace(folder + ".part", folder)
    return os.path.join(folder, "package")


def add_mathjax(engines: set[str]) -> None:
    with ThreadPoolExecutor(2) as pool:
        mathjax, font = pool.map(fetch, ("mathjax", "font"))
    to = os.path.join(CONTENT, "mathjax")
    os.makedirs(to)
    for name in engines:
        if not os.path.exists(os.path.join(mathjax, name)):
            fail(f"MathJax {MATHJAX} has no {name}")
        shutil.copy2(os.path.join(mathjax, name), to)
    shutil.copytree(os.path.join(mathjax, "input"), os.path.join(to, "input"))
    os.makedirs(os.path.join(to, "a11y"))         # the equations for screen readers
    shutil.copy2(os.path.join(mathjax, "a11y", "assistive-mml.js"), os.path.join(to, "a11y"))
    shutil.copy2(os.path.join(mathjax, "LICENSE"), to)
    shutil.copy2(os.path.join(APP, "web", "mathjax-offline.js"), to)
    kind = "svg" if any("svg" in e for e in engines) else "chtml"
    fonts = os.path.join(to, "fonts", "mathjax-newcm-font")
    shutil.copytree(os.path.join(font, kind), os.path.join(fonts, kind))
    shutil.copy2(os.path.join(font, kind + ".js"), fonts)


# ---- icons ----------------------------------------------------------------------

def icon(background: str, accent: str):
    """app/icon.png, or a plain open book in the app's colours. Returns a square image."""
    from PIL import Image, ImageDraw
    own = os.path.join(APP, "icon.png")
    if os.path.exists(own):
        image = Image.open(own).convert("RGBA")
        if image.width != image.height or image.width < 512:
            fail(f"app/icon.png is {image.width}x{image.height}: it must be square, at least 512 px")
        return image
    image = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((32, 32, 992, 992), 200, fill=background)
    for side in (-1, 1):
        def x(v):
            return 512 + side * v
        draw.polygon([(x(14), 360), (x(330), 270), (x(330), 700), (x(14), 790)], fill="#FFFFFF")
        for y in (430, 520, 610):
            draw.line([(x(75), y - 17 + 14), (x(270), y - 73 + 14)], fill=accent, width=34)
    return image


def draw_assets(folder: str, cfg: dict) -> str:
    """Every logo size the Start menu, taskbar and Store use. Returns the .ico."""
    from PIL import Image
    os.makedirs(folder)
    art = icon(cfg["background"], cfg["accent"])

    def save(name: str, w: int, h: int, share: float) -> None:
        side = max(1, round(min(w, h) * share))
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.alpha_composite(art.resize((side, side), Image.LANCZOS), ((w - side) // 2, (h - side) // 2))
        canvas.save(os.path.join(folder, name))
    for scale in (100, 125, 150, 200, 400):
        for name, w, h, share in (("Square44x44Logo", 44, 44, 1), ("StoreLogo", 50, 50, 1),
                                  ("Square150x150Logo", 150, 150, .66), ("Wide310x150Logo", 310, 150, .66)):
            save(f"{name}.scale-{scale}.png", round(w * scale / 100), round(h * scale / 100), share)
    for size in (16, 20, 24, 30, 32, 36, 40, 48, 60, 64, 72, 80, 96, 256):
        for form in ("", "_altform-unplated", "_altform-lightunplated"):
            save(f"Square44x44Logo.targetsize-{size}{form}.png", size, size, 1)
    ico = os.path.join(OUT, "work", "app.ico")
    art.save(ico, sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    return ico


# ---- the program and the package -------------------------------------------------

def run(cmd: list[str], env: dict | None = None) -> str:
    p = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        fail(f"`{' '.join(cmd[:3])} ...` failed (exit {p.returncode}):\n{(p.stdout + p.stderr)[-4000:]}")
    return p.stdout


def compile_shell(cfg: dict, ico: str) -> None:
    dotnet = shutil.which("dotnet")
    if not dotnet or not run([dotnet, "--list-sdks"]).strip():
        fail("the .NET SDK is missing: winget install Microsoft.DotNet.SDK.10")
    # the native compiler finds the Visual C++ linker through vswhere.exe
    installer = os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft Visual Studio", "Installer")
    if not os.path.exists(os.path.join(installer, "vswhere.exe")):
        fail("the Visual C++ build tools are missing: install Visual Studio (or its Build Tools) "
             "with \"Desktop development with C++\"")
    # environment variables, because a name may hold characters MSBuild's command line splits on
    env = dict(os.environ, APP_NAME=cfg["name"], APP_EXE=cfg["exe"], APP_VERSION=cfg["version"] + ".0",
               APP_ICON=ico, PATH=os.environ["PATH"] + os.pathsep + installer, DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1", DOTNET_CLI_UI_LANGUAGE="en")
    run([dotnet, "publish", os.path.join(APP, "shell", "StudyGuide.csproj"), "-c", "Release", "-o", RUN], env)
    for extra in ("WebView2Loader.dll", cfg["exe"] + ".dll.config"):      # only classic programs use them
        if os.path.exists(os.path.join(RUN, extra)):
            os.remove(os.path.join(RUN, extra))
    # Microsoft's certification kit looks for the descriptions of the libraries beside the program
    shutil.copy2(nuget("Microsoft.Web.WebView2", "lib", "Microsoft.Web.WebView2.Core.winmd"), RUN)
    shutil.copy2(nuget("Microsoft.UI.Xaml", "lib", "uap10.0", "Microsoft.UI.Xaml.winmd"), RUN)


def nuget(package: str, *path: str) -> str:
    """A file of a NuGet package that the project restored; the path may hold a *."""
    assets = json.loads(read(os.path.join(APP, "shell", "obj", "project.assets.json")))
    versioned = next(k for k in assets["libraries"] if k.startswith(package + "/"))
    for folder in assets["packageFolders"]:
        found = glob.glob(os.path.join(folder, versioned.lower(), *path))
        if found:
            return found[0]
    fail(f"{path[-1]} was not found in the NuGet package {versioned}")


def sdk_tool(name: str) -> str:
    """makeappx/makepri from the NuGet package that the project restored."""
    return nuget("Microsoft.Windows.SDK.BuildTools", "bin", "*", "x64", name)


def manifest(cfg: dict) -> str:
    text = read(os.path.join(APP, "AppxManifest.template.xml"))
    values = dict(cfg, version=cfg["version"] + ".0")
    for key in ("identity_name", "publisher", "publisher_display_name", "version", "name", "description", "exe", "background"):
        text = text.replace(f"@{key.upper()}@", escape(values[key], {'"': "&quot;"}))
    left = re.findall(r"@[A-Z_]+@", text.replace("@NAMES@", ""))
    if left:
        fail(f"app/AppxManifest.template.xml: nothing fills {left}")
    return text


def pack(cfg: dict) -> str:
    # The resource index covers the logos only, so it is made in a folder of its own.
    work = os.path.join(OUT, "work", "pri")
    write(os.path.join(work, "AppxManifest.xml"), manifest(cfg))
    shutil.copytree(os.path.join(RUN, "Assets"), os.path.join(work, "Assets"))
    makepri, config = sdk_tool("makepri.exe"), os.path.join(OUT, "work", "priconfig.xml")
    run([makepri, "createconfig", "/cf", config, "/dq", "fa-IR", "/pv", "10.0.0", "/o"])
    # without this, the 400 % logos would be split into packages of their own
    write(config, re.sub(r"<packaging>.*?</packaging>", "", read(config), flags=re.S))
    run([makepri, "new", "/pr", work, "/cf", config, "/mn", os.path.join(work, "AppxManifest.xml"),
         "/of", os.path.join(RUN, "resources.pri"), "/o"])
    shutil.copy2(os.path.join(work, "AppxManifest.xml"), RUN)
    package = os.path.join(OUT, f"{cfg['exe']}_{cfg['version']}.msix")
    run([sdk_tool("makeappx.exe"), "pack", "/d", RUN, "/p", package, "/o"])
    return package


# ---- the test ---------------------------------------------------------------------

def judge(results: list[dict], pages: int) -> list[str]:
    """What is wrong in the app's own report, in words."""
    bad = []
    if len(results) != pages:
        bad.append(f"{len(results)} of {pages} pages were opened")
    if results and not any(r["links"] for r in results):
        bad.append("no link to the first page was found to click")
    for r in results:
        s, say = r["state"], lambda text: bad.append(f"{r['page']}: {text}")
        if r["blocked"]:
            say("asked for the internet: " + ", ".join(sorted(set(r["blocked"]))[:3]))
        for link in r["links"]:
            if link["got"] != link["to"]:
                say(f"a click on the link to {link['to']} did not open it")
        if not r["loaded"] or not s:
            say("did not finish loading")
            continue
        if s["mathDone"] < s["math"]:
            say(f"{s['math'] - s['mathDone']} of {s['math']} equations were not set")
        if s["mathErrors"]:
            say(f"{s['mathErrors']} equations show an error")
        if not s["font"]:
            say("the Persian font is not used")
        if s["brokenImages"]:
            say("pictures missing: " + ", ".join(s["brokenImages"][:3]))
        if s["sections"] != s["expected"]:
            say(f"study buttons on {s['sections']} of {s['expected']} sections")
        if not s["search"]:
            say("the search index did not load")
        if s["problems"]:
            say("script errors: " + "; ".join(map(str, s["problems"][:3])))
    return bad


def try_app(*args: str) -> str:
    return run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                os.path.join(APP, "shell", "try-app.ps1"), *args])


def test(cfg: dict, pages: int) -> None:
    """Install the app for a moment under another identity, so that an installed copy
    of the book and its notes are never touched, and let it open every page."""
    trial = dict(cfg, identity_name=cfg["exe"][:40] + ".BuildTest", name=cfg["name"] + " (test)")
    real = os.path.join(RUN, "AppxManifest.xml")
    write(real, manifest(trial))
    try:
        family = try_app("-Folder", RUN, "-Name", trial["identity_name"], "-Argument", "--test").split()[0]
        state = os.path.join(os.environ["LOCALAPPDATA"], "Packages", family, "LocalState", "test")
        report, error = os.path.join(state, "report.json"), os.path.join(state, "error.txt")
        end = time.monotonic() + 60 + 30 * pages
        while not os.path.exists(report):
            if os.path.exists(error):
                fail("the app could not test itself: " + read(error))
            if time.monotonic() > end:
                fail("the app did not finish its test (was its window minimised or closed?)")
            time.sleep(.2)
        results = json.loads(read(report))
        shutil.copy2(report, os.path.join(OUT, "test-report.json"))
        os.makedirs(os.path.join(OUT, "shots"))
        for shot in glob.glob(os.path.join(state, "*.png")):
            shutil.copy2(shot, os.path.join(OUT, "shots"))
    finally:
        try_app("-Name", trial["identity_name"], "-Remove")
        write(real, manifest(cfg))
    bad = judge(results, pages)
    if bad:
        fail("the finished app has faults:\n  " + "\n  ".join(bad))
    print(f"opened {len(results)} pages in the app: {sum(r['state']['mathDone'] for r in results)} equations set, "
          f"{sum(len(r['links']) for r in results)} links to a first page clicked, "
          "no page asked for the internet, no script errors, no missing pictures")


def main() -> int:
    booklib.utf8_console()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-test", action="store_true", help="do not open every page in the finished app")
    args = ap.parse_args()
    if sys.platform != "win32":
        fail("the Windows app can only be built on Windows")
    if not os.path.exists(os.path.join(BOOK, "index.html")):
        fail("no website in _book/: run python tools/build_all.py first")
    title = yaml.safe_load(read(os.path.join(ROOT, "_quarto.yml")))["book"]["title"]
    cfg = settings(yaml.safe_load(read(os.path.join(APP, "app.yml"))), title)
    built = os.path.getmtime(os.path.join(BOOK, "index.html"))
    newer = [booklib.rel(f) for f in booklib.all_source_files() if os.path.getmtime(f) > built]
    if newer:
        print(f"WARNING: changed after _book/ was built, so the app has the old text: {', '.join(newer[:5])}")

    if os.path.isdir(OUT):
        try:
            shutil.rmtree(OUT)
        except OSError as exc:
            fail(f"_app/ is in use, close the app first ({exc})")
    os.makedirs(os.path.join(OUT, "work"))
    with ThreadPoolExecutor(2) as pool:           # they do not depend on each other
        content = pool.submit(build_content, title, cfg["accent"])
        shell = pool.submit(lambda: compile_shell(cfg, draw_assets(os.path.join(RUN, "Assets"), cfg)))
        pages = content.result()
        shell.result()
    package = pack(cfg)
    if not args.no_test:
        test(cfg, pages)
    shutil.rmtree(os.path.join(OUT, "work"))
    print("\n  try it:  Add-AppxPackage -Register _app\\run\\AppxManifest.xml   (then the Start menu)")
    print(f"  upload:  {os.path.relpath(package, ROOT)}  ({os.path.getsize(package) / 2**20:.1f} MB)")
    left = placeholders(cfg)
    if left:
        print(f"\nNOT READY FOR THE STORE: app/app.yml still has placeholders in {', '.join(left)} "
              "(docs/WINDOWS-APP.md, step 2)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
