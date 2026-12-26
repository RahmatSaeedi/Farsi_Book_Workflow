-- theme/chapter-number.lua -- every chapter prints its OWN number.
--
-- LaTeX counts chapters from 1 in every document, so Chapter 57 was "chapter 1"
-- in its volume and in its own draft, and every «فصل ۵۷» in the text pointed at a
-- number that no volume printed.
-- The label {#sec-chNN} already carries the true number: set the counter from
-- it. In the full book this changes nothing (the counter is already NN-1).
--
-- PDF only. For EPUB the same is done by `number-offset` in the scratch
-- profiles of tools/draft.py and tools/build_volume.py (contiguous chapters).
if not quarto.doc.is_format("latex") then return {} end

return {
  Header = function(h)
    if h.level ~= 1 then return nil end
    local n = h.identifier:match("^sec%-ch(%d%d)$")
    if not n then return nil end
    return { pandoc.RawBlock("latex",
      string.format("\\setcounter{chapter}{%d}", tonumber(n) - 1)), h }
  end
}
