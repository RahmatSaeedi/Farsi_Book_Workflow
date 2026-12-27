/* The study layer of the Windows app: progress, bookmarks, notes, "continue
   reading", text size, and answers that stay closed until the reader asks.
   tools/build_app.py adds it to every page, after study-index.js, which holds
     BOOK = {title, pages: [{href, title, sections: [{id, title}]}]}.
   Everything is kept on this computer only: in localStorage, and through the app's
   window (Program.cs, class Saved) in a file, because Windows ends the app the moment
   its window closes, before the browser part has written localStorage to the disk. */
(function () {
  "use strict";
  const STORE = "study.v1";                    // never rename: readers' notes live here
  const root = document.documentElement;
  const base = new URL("..", document.currentScript.src);          // the book's top folder
  const here = decodeURIComponent(location.pathname.slice(base.pathname.length)) || "index.html";
  const page = BOOK.pages.find(p => p.href === here);
  const fa = n => String(n).replace(/\d/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]);

  // ---- what the reader did -------------------------------------------------
  if (window.studySaved && !sessionStorage.getItem("study.restored")) {   // once per start of the app
    localStorage.setItem(STORE, window.studySaved);
    sessionStorage.setItem("study.restored", "1");
  }
  function load() {
    let s = {};
    try { s = JSON.parse(localStorage.getItem(STORE)) || {}; } catch (e) { /* damaged: start again */ }
    return Object.assign({ done: {}, marks: {}, notes: {}, last: null, size: 100 }, s);
  }
  function change(edit) {                      // read again first: a second window may be open
    const s = load();
    edit(s);
    const text = JSON.stringify(s);
    localStorage.setItem(STORE, text);
    if (window.chrome && chrome.webview) chrome.webview.postMessage(text);
    return s;
  }

  // A label such as sec-ch02-a-amplitude is unique in the book and survives a
  // renamed file; an automatic id is only unique inside its page.
  const keyOf = (href, id) => id.startsWith("sec-") ? id : href + "#" + id;
  const places = new Map();
  for (const p of BOOK.pages)
    for (const s of p.sections)
      places.set(keyOf(p.href, s.id), { title: s.title, page: p, url: new URL(p.href, base).href + "#" + encodeURIComponent(s.id) });

  // ---- small helpers -------------------------------------------------------
  function el(tag, attrs, ...children) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {}))
      if (k.startsWith("on")) e.addEventListener(k.slice(2), v); else if (v !== null) e.setAttribute(k, v);
    e.append(...children.filter(c => c !== null));
    return e;
  }
  const button = (text, onclick, cls) => el("button", { type: "button", class: "study-btn " + (cls || ""), onclick }, text);
  const meter = (n, all) => el("div", { class: "study-meter", role: "progressbar", "aria-valuemin": 0, "aria-valuemax": all, "aria-valuenow": n },
    el("i", { style: "width:" + (all ? 100 * n / all : 0) + "%" }));
  const doneIn = (p, s) => p.sections.filter(x => s.done[keyOf(p.href, x.id)]).length;

  function setSize(size) {
    root.style.fontSize = size === 100 ? "" : size + "%";
  }
  function stepSize(by) {
    const s = change(s => { s.size = by === 0 ? 100 : Math.min(180, Math.max(70, s.size + by)); });
    // Larger text makes the page longer: keep the paragraph being read where it is.
    const column = document.querySelector("main").getBoundingClientRect();
    const reading = scrollY && document.elementsFromPoint(column.left + column.width / 2, innerHeight / 4)
      .find(e => e.closest("main section") && e.tagName !== "SECTION");
    const before = reading && reading.getBoundingClientRect().top;
    setSize(s.size);
    if (reading) scrollBy({ top: reading.getBoundingClientRect().top - before, behavior: "instant" });
    const label = document.querySelector(".study-size");
    if (label) label.textContent = fa(s.size) + "٪";
  }

  // ---- under every section -------------------------------------------------
  function addBar(section, title) {
    const key = keyOf(here, section.id);
    const s = load();
    const done = button("", () => { change(s => { if (s.done[key]) delete s.done[key]; else s.done[key] = Date.now(); }); paint(); });
    const mark = button("", () => { change(s => { if (s.marks[key]) delete s.marks[key]; else s.marks[key] = { title, at: Date.now() }; }); paint(); });
    const note = el("textarea", { class: "study-note", "aria-label": "یادداشت: " + title, placeholder: "یادداشت شما درباره این بخش", dir: "auto" });
    note.value = s.notes[key] ? s.notes[key].text : "";
    note.hidden = !note.value;
    note.addEventListener("input", () => change(s => {
      if (note.value.trim()) s.notes[key] = { title, text: note.value, at: Date.now() }; else delete s.notes[key];
    }));
    const write = button("یادداشت", () => { note.hidden = !note.hidden; if (!note.hidden) note.focus(); });
    function paint() {
      const s = load();
      done.setAttribute("aria-pressed", !!s.done[key]);
      done.textContent = s.done[key] ? "✓ خوانده شد" : "این بخش را خواندم";
      mark.setAttribute("aria-pressed", !!s.marks[key]);
      mark.textContent = s.marks[key] ? "★ نشان شده" : "☆ نشان کن";
    }
    paint();
    section.append(el("div", { class: "study-bar" }, done, mark, write, note));
  }

  // hidden="until-found" keeps the answers reachable: Ctrl+F and links open them.
  function closeAnswers(section) {
    const box = el("div", { hidden: "until-found" });
    const bar = section.querySelector(":scope > .study-bar");
    for (const node of [...section.childNodes])
      if (node !== bar && !/^H[1-6]$/.test(node.nodeName)) box.append(node);
    const open = button("نمایش پاسخ‌ها", () => show(box.hidden));
    function show(yes) {
      if (yes) box.removeAttribute("hidden"); else box.setAttribute("hidden", "until-found");
      open.textContent = yes ? "پنهان کردن پاسخ‌ها" : "نمایش پاسخ‌ها";
      open.setAttribute("aria-expanded", yes);
    }
    show(false);
    box.addEventListener("beforematch", () => show(true));
    let wasClosed = false;
    addEventListener("beforeprint", () => { wasClosed = !!box.hidden; show(true); });
    addEventListener("afterprint", () => { if (wasClosed) show(false); });
    section.insertBefore(el("div", { class: "study-answers" }, open), bar);
    section.insertBefore(box, bar);
  }

  // ---- the panel -----------------------------------------------------------
  function savedList(entries, s, remove, body) {
    if (!entries.length) return el("p", { class: "study-quiet" }, "هنوز چیزی اینجا نیست.");
    const order = [...places.keys()];
    entries.sort((a, b) => order.indexOf(a[0]) - order.indexOf(b[0]));
    return el("ul", {}, ...entries.map(([key, item]) => {
      const place = places.get(key);           // gone if a later edition dropped the section
      return el("li", {},
        el("div", { class: "study-row" },
          place ? el("a", { href: place.url, class: "study-grow", onclick: () => panel.close() }, place.title)
                : el("span", { class: "study-grow" }, item.title + " (در این ویرایش نیست)"),
          remove ? button("حذف", () => { remove(key); fill(); refresh(key); }) : null),
        place ? el("div", { class: "study-quiet" }, place.page.title) : null,
        body ? el("p", { class: "study-text", dir: "auto" }, body(item)) : null);
    }));
  }
  function refresh(key) {                       // a bookmark removed in the panel: redraw its button
    document.dispatchEvent(new CustomEvent("study-change", { detail: key }));
  }

  function saveNotes() {
    const s = load();
    const lines = [BOOK.title, ""];
    for (const [key, n] of Object.entries(s.notes)) {
      const place = places.get(key);
      lines.push("## " + (place ? place.page.title + " / " + place.title : n.title), "", n.text, "");
    }
    const url = URL.createObjectURL(new Blob(["\ufeff" + lines.join("\r\n")], { type: "text/plain" }));
    el("a", { href: url, download: "یادداشت‌ها.txt" }).click();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
  }

  const panel = el("dialog", { class: "study-panel", dir: "rtl", "aria-label": "راهنمای مطالعه" });
  panel.addEventListener("click", e => { if (e.target === panel) panel.close(); });
  function fill() {
    const s = load();
    const chapters = BOOK.pages.filter(p => p.sections.length);
    panel.replaceChildren(
      el("div", { class: "study-row" },
        el("strong", { class: "study-grow" }, "راهنمای مطالعه"),
        button("بستن", () => panel.close())),
      el("h2", {}, "اندازه متن"),
      el("div", { class: "study-row" },
        el("button", { type: "button", class: "study-btn", "aria-label": "کوچک‌تر", onclick: () => stepSize(-10) }, "−"),
        el("span", { class: "study-size", "aria-live": "polite" }, fa(s.size) + "٪"),
        el("button", { type: "button", class: "study-btn", "aria-label": "بزرگ‌تر", onclick: () => stepSize(10) }, "+")),
      el("h2", {}, "نشان‌شده‌ها"),
      savedList(Object.entries(s.marks), s, key => change(s => { delete s.marks[key]; })),
      el("h2", {}, "یادداشت‌ها"),
      savedList(Object.entries(s.notes), s, null, n => n.text),
      Object.keys(s.notes).length ? button("ذخیره یادداشت‌ها در فایل", saveNotes) : "",
      el("h2", {}, "پیشرفت"),
      el("ul", {}, ...chapters.map(p => {
        const n = doneIn(p, s);
        return el("li", {},
          el("div", { class: "study-row" },
            el("a", { href: new URL(p.href, base).href, class: "study-grow" }, p.title),
            el("span", { class: "study-quiet" }, fa(n) + " از " + fa(p.sections.length))),
          meter(n, p.sections.length));
      })),
      el("p", { class: "study-quiet", style: "margin-top:1.5rem" },
        "پیشرفت، نشان‌ها و یادداشت‌ها فقط روی همین رایانه می‌ماند و با حذف برنامه پاک می‌شود."));
  }

  // ---- first page ----------------------------------------------------------
  function addHome(main) {
    const s = load();
    let all = 0, n = 0;
    for (const p of BOOK.pages) { all += p.sections.length; n += doneIn(p, s); }
    const last = s.last && places.get(s.last);
    const first = BOOK.pages.find(p => p.sections.length && p.href.startsWith("chapters/")) || BOOK.pages.find(p => p.sections.length);
    const go = (text, url) => el("a", { href: url, class: "study-btn main", style: "text-decoration:none" }, text);
    const card = el("div", { class: "study-home" });
    if (last) card.append(
      el("p", {}, el("strong", {}, "ادامه مطالعه: "), last.page.title + "، " + last.title),
      el("div", { class: "study-row" }, go("ادامه", last.url),
        el("span", { class: "study-quiet" }, fa(n) + " از " + fa(all) + " بخش خوانده شده")));
    else if (first) card.append(
      el("p", {}, "این کتاب بدون اینترنت کار می‌کند. زیر هر بخش می‌توانید آن را «خوانده‌شده» علامت بزنید، نشان کنید یا یادداشت بنویسید. فهرست همه این‌ها در دکمه «راهنمای مطالعه» است."),
      go("شروع: " + first.title, new URL(first.href, base).href));
    main.prepend(card);
  }

  // ---- start ---------------------------------------------------------------
  const problems = [];
  addEventListener("error", e => problems.push(e.target && e.target.src || e.message || "error"), true);
  addEventListener("unhandledrejection", e => problems.push("promise: " + (e.reason && e.reason.message || e.reason)));
  setSize(load().size);

  document.addEventListener("DOMContentLoaded", async () => {
    const main = document.querySelector("main");
    const sections = [];
    for (const s of page ? page.sections : []) {
      const node = document.getElementById(s.id);
      if (node) { addBar(node, s.title); sections.push(node); }
    }
    if (here === "index.html" && main) addHome(main);
    document.addEventListener("study-change", e => {
      for (const node of sections) if (keyOf(here, node.id) === e.detail) {
        node.querySelector(":scope > .study-bar").remove();
        addBar(node, places.get(e.detail).title);
      }
    });
    document.body.append(panel, el("button", { type: "button", class: "study-btn main study-open",
      onclick: () => { fill(); panel.showModal(); } }, "راهنمای مطالعه"));

    addEventListener("keydown", e => {
      if (!e.ctrlKey || e.altKey) return;
      const by = { "+": 10, "=": 10, "-": -10, "0": 0 }[e.key];
      if (by !== undefined) { e.preventDefault(); stepSize(by); }
    });
    addEventListener("wheel", e => { if (e.ctrlKey) { e.preventDefault(); stepSize(e.deltaY < 0 ? 10 : -10); } }, { passive: false });

    // Remember the section at the top of the window.
    let timer = 0;
    addEventListener("scroll", () => {
      if (timer) return;
      timer = setTimeout(() => {
        timer = 0;
        let current = null;
        for (const node of sections) if (node.getBoundingClientRect().top < innerHeight / 3) current = node;
        if (current) change(s => { s.last = keyOf(here, current.id); });
      }, 400);
    }, { passive: true });

    // Equations first: they are measured on the page, so nothing may be closed before.
    if (window.MathJax && MathJax.startup) await MathJax.startup.promise.catch(e => problems.push("MathJax: " + e.message));
    for (const node of sections) if (/-(solutions|answers?|yoursteps)$/.test(node.id)) closeAnswers(node);
    if (location.hash) {                       // the text above moved while the equations were set
      const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (target) target.scrollIntoView();
    }
    await document.fonts.ready;

    // Read by the app's own test (Program.cs, --test); see tools/build_app.py.
    const search = await fetch(new URL("search.json", base)).then(r => r.json()).then(j => j.length, () => 0);
    window.study = { report: () => ({
      // simple symbols (a superscript, an italic letter) may be plain HTML: only TeX still
      // in its \\( \\) or \\[ \\] signs, or already set, is an equation to count
      math: [...document.querySelectorAll("span.math")].filter(e => e.querySelector("mjx-container") || /\\[(\[]/.test(e.textContent)).length,
      mathDone: document.querySelectorAll("span.math mjx-container").length,
      mathErrors: document.querySelectorAll("mjx-merror").length,
      font: [...document.fonts].some(f => f.family.includes("Vazirmatn") && f.status === "loaded"),
      brokenImages: [...document.images].filter(i => i.complete && !i.naturalWidth).map(i => i.src),
      sections: sections.length, expected: page ? page.sections.length : 0,
      search, problems }) };
  });
})();
