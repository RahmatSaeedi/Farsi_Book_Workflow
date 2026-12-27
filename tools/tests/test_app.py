"""The Windows app edition: do its rules hold, and does its judge see a fault?

    python -m pytest -q tools/tests/test_app.py

Needs no Windows and no build: it tests the parts of tools/build_app.py that decide.
"""
import copy
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build_app as app  # noqa: E402

GOOD = {"name": "", "description": "x", "version": "1.2.3", "exe": "MyBook", "identity_name": "1Me.MyBook",
        "publisher": "CN=ABC", "publisher_display_name": "Me", "background": "#000000", "accent": "#ffffff"}

HTML = """<html><head><script src="https://cdnjs.cloudflare.com/polyfill/v3/polyfill.min.js?features=es6"></script>
<script defer="" src="https://cdn.jsdelivr.net/npm/mathjax@4/tex-chtml.js" type="text/javascript"></script></head>
<body><a class="sidebar-link" href="../index.html">x</a><h1 class="title"><span class="chapter-number">2</span> دامنه</h1>
<section id="sec-ch02-map" class="level2"><h2><span class="header-section-number">2.1</span> نقشه</h2></section>
<section id="sec-ch02-a" class="level2"><h2>گروه</h2>
<section id="sec-ch02-a-one" class="level3"><h3>درس \\(T\\)</h3><section id="x" class="level5"><h5>ریز</h5></section></section></section>
</body></html>"""


def test_page_takes_nothing_from_the_internet():
    out = app.offline_html(HTML, 1)
    page = app.Page(out)
    assert not [a for a in page.loads if app.is_remote(a)]
    assert out.index("mathjax-offline.js") < out.index("../mathjax/tex-chtml.js")
    assert "../study/study.js" in out


def test_an_unknown_remote_script_stays_visible_to_the_check():
    out = app.offline_html(HTML.replace("</head>", '<script src="//cdn.example.org/a.js"></script></head>'), 1)
    assert [a for a in app.Page(out).loads if app.is_remote(a)] == ["//cdn.example.org/a.js"]


@pytest.mark.parametrize("css", [
    '@import"https://fonts.googleapis.com/css2?family=A:wght@300;400&display=swap";b{color:red}',
    "@import url('https://fonts.googleapis.com/css2?family=A:wght@100..900&display=swap');b{color:red}",
])
def test_web_font_import_is_removed_and_nothing_else(css):
    assert app.offline_css(css) == "b{color:red}"


def test_lessons_are_counted_not_their_group():
    page = app.Page(HTML)
    assert page.title == "دامنه"
    assert app.study_sections(page) == [{"id": "sec-ch02-map", "title": "نقشه"},
                                        {"id": "sec-ch02-a-one", "title": "درس T"}]


def test_a_lesson_that_holds_lessons_is_a_group():
    html = HTML.replace('id="sec-ch02-a"', 'id="sec-ch02-k-derivations"').replace("sec-ch02-a-one", "sec-ch02-k-one")
    assert [s["id"] for s in app.study_sections(app.Page(html))] == ["sec-ch02-map", "sec-ch02-k-one"]


def test_pages_are_named_by_their_number():
    page = app.Page(HTML)
    assert app.page_name("chapters/02-x.html", page, HTML) == "فصل ۲: دامنه"
    assert app.page_name("appendices/B-x.html", page, HTML) == "پیوست B: دامنه"
    menu = '<a href="./index.html" class="y">\n <span class="menu-text">پیش‌گفتار</span></a>'
    assert app.page_name("index.html", page, menu) == "پیش‌گفتار"


def test_a_reference_without_a_number_is_seen():
    assert app.unresolved('<a href="#eq-ch02-x">معادله <span>eq-ch02-x</span></a>') == ["eq-ch02-x"]
    assert app.unresolved('<a href="#eq-ch02-x">معادله <span>2.1</span></a>') == []


def test_settings():
    assert app.settings(GOOD, "عنوان")["name"] == "عنوان"
    assert app.placeholders(app.settings(GOOD, "x")) == []


@pytest.mark.parametrize("key,value", [
    ("version", "0.9.0"), ("version", "1.0"), ("version", "1.0.70000"), ("exe", "کتاب"), ("exe", "a b"),
    ("identity_name", "a_b"), ("publisher", "Me"), ("description", ""), ("accent", "red")])
def test_settings_the_store_would_refuse(key, value):
    with pytest.raises(SystemExit):
        app.settings(dict(GOOD, **{key: value}), "x")


def test_manifest_escapes_names():
    text = app.manifest(app.settings(dict(GOOD, name='A & "B" <C>'), "x"))
    import xml.dom.minidom
    assert 'A & "B" <C>' in xml.dom.minidom.parseString(text).getElementsByTagName("DisplayName")[0].firstChild.data
    assert 'Version="1.2.3.0"' in text


def test_the_app_asks_for_no_capability():
    """Full trust would need Microsoft's approval, and the book promises to stay offline."""
    text = app.manifest(app.settings(GOOD, "x"))
    import xml.dom.minidom
    names = {e.tagName for e in xml.dom.minidom.parseString(text).getElementsByTagName("*")}
    assert not [n for n in names if "Capabilit" in n]
    assert "FullTrust" not in text


FINE = {"page": "a.html", "loaded": True, "blocked": [],
        "links": [{"to": "https://book.example/index.html", "got": "https://book.example/index.html"}], "state": {
    "math": 3, "mathDone": 3, "mathErrors": 0, "font": True, "brokenImages": [], "sections": 2, "expected": 2,
    "search": 9, "problems": []}}


def test_judge_accepts_a_good_page():
    assert app.judge([FINE], 1) == []


@pytest.mark.parametrize("fault", [
    {"links": []}, {"links": [{"to": "https://book.example/index.html", "got": None}]},
    {"blocked": ["https://x/"]}, {"loaded": False}, {"state": None}, {"mathDone": 2}, {"mathErrors": 1},
    {"font": False}, {"brokenImages": ["a.svg"]}, {"sections": 1}, {"search": 0}, {"problems": ["e"]}])
def test_judge_sees_the_fault(fault):
    result = copy.deepcopy(FINE)
    for key, value in fault.items():
        (result if key in result else result["state"])[key] = value
    assert app.judge([result], 1)


def test_judge_sees_a_page_that_was_not_opened():
    assert app.judge([FINE], 2)
