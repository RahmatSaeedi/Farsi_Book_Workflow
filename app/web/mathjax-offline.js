/* Runs after the book's own MathJax settings (theme/mathjax-config.html) and before
   MathJax itself: take the fonts from the app, and leave out the parts (menu, speech)
   that would fetch more files or that have no Persian. */
(function () {
  const M = window.MathJax = window.MathJax || {};
  M.loader = M.loader || {};
  M.loader.paths = Object.assign({}, M.loader.paths, { fonts: new URL("fonts", document.currentScript.src).href });
  M.options = Object.assign({}, M.options, { enableMenu: false, enableExplorer: false, enableAssistiveMml: true });
  M.options.menuOptions = { settings: { enrich: false, speech: false, braille: false, collapsible: false, assistiveMml: true } };
})();
