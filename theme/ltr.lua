-- theme/ltr.lua — left-to-right "islands" inside RTL Persian text.
--
-- Usage in .qmd:
--   inline:  the field is [B_0]{.ltr} tesla
--   block:   ::: {.ltr}
--            (English paragraph / ASCII diagram)
--            :::
--
-- Output:
--   * HTML  -> adds dir="ltr" (CSS in theme/custom.scss isolates direction)
--   * LaTeX -> wraps inline runs in babel's \babelsublr{...} (bidi=basic) and
--              blocks in \begin{otherlanguage}{english}. Math ($...$) and code
--              already stay LTR automatically.

local function has_ltr(el)
  return el.classes and el.classes:includes('ltr')
end

-- A run that starts with "+" or "-" followed by a letter (a location tag such as
-- +H03) makes \babelsublr read a signed number and fail ("Missing number");
-- an empty group in front stops that, and changes nothing else.
local function starts_with_sign(content)
  local first = content[1]
  if not (first and first.t == 'Str') then return false end
  -- ASCII + or -, and the en/em dashes and minus sign that LaTeX output
  -- writes as -- / --- / a minus (all read as a sign by \babelsublr)
  return first.text:match('^[%+%-]') ~= nil
      or first.text:sub(1, 3) == '\u{2013}' or first.text:sub(1, 3) == '\u{2014}'
      or first.text:sub(1, 3) == '\u{2212}'
end

-- Short runs that must stay on one line: the number of a standard
-- ("IEC 62109-1:2026", boxed because it also breaks at its hyphens) and a value
-- with its unit ("60 MW", only the space is made unbreakable). Runs with math,
-- links or emphasis are left alone.
local PUBLISHERS = { IEC=true, ISO=true, IEEE=true, EN=true, NFPA=true, UL=true, CISPR=true, ASTM=true,
  IPC=true, NIST=true, DIN=true, GOST=true, INSO=true, CIGRE=true, ANSI=true, JCGM=true }
local function keep_kind(content)
  for _, x in ipairs(content) do
    if x.t ~= 'Str' and x.t ~= 'Space' and x.t ~= 'SoftBreak' then return nil end
  end
  local text = pandoc.utils.stringify(content)
  if PUBLISHERS[text:match('^[A-Z]+') or ''] and text:find('%d') and #text < 26 then return 'box' end
  if #text <= 16 and text:match('^[^ A-Za-z]*%d[^ A-Za-z]* [^ ]+$') then return 'value' end
  return nil
end

local function unbreakable(content)
  return content:map(function(x)
    if x.t == 'Str' then return x end
    return pandoc.Str('\u{00A0}')
  end)
end

-- LaTeX side uses babel's \babelsublr{...} (bidi=basic) to force an LTR run.
function Span(el)
  if not has_ltr(el) then return nil end
  local kind = keep_kind(el.content)
  if kind then el.content = unbreakable(el.content) end
  if FORMAT:match('latex') then
    local open = starts_with_sign(el.content) and '\\babelsublr{{}' or '\\babelsublr{'
    local out = pandoc.List({ pandoc.RawInline('latex', open) })
    out:extend(el.content)
    out:insert(pandoc.RawInline('latex', '}'))
    if kind == 'box' then
      out:insert(1, pandoc.RawInline('latex', '\\mbox{'))
      out:insert(pandoc.RawInline('latex', '}'))
    end
    return out
  else
    if kind then el.attributes['style'] = 'white-space: nowrap' end
    el.attributes['dir'] = 'ltr'
    return el
  end
end

function Div(el)
  if not has_ltr(el) then return nil end
  if FORMAT:match('latex') then
    local out = pandoc.List({ pandoc.RawBlock('latex', '\\begin{otherlanguage}{english}') })
    out:extend(el.content)
    out:insert(pandoc.RawBlock('latex', '\\end{otherlanguage}'))
    return out
  else
    el.attributes['dir'] = 'ltr'
    return el
  end
end

-- Inline `code` is (almost always) English/ASCII: force it LTR in PDF so
-- punctuation isn't reordered. (HTML handles this via CSS in custom.scss.)
-- A long name without spaces (a file, a register key) may break after _ . / -
local ZWSP = "\u{200B}"
function Code(el)
  if FORMAT:match('latex') then
    if utf8.len(el.text) and utf8.len(el.text) >= 14 and not el.text:find("[%s\128-\255]") then
      local t = el.text:gsub("[\\{}$&#%%~^_]", {
        ["\\"] = "\\textbackslash{}", ["{"] = "\\{", ["}"] = "\\}", ["$"] = "\\$",
        ["&"] = "\\&", ["#"] = "\\#", ["%"] = "\\%", ["~"] = "\\textasciitilde{}",
        ["^"] = "\\textasciicircum{}", ["_"] = "\\_\\allowbreak{}" })
      t = t:gsub("([%./%-])(%w)", "%1\\allowbreak{}%2")
      return { pandoc.RawInline('latex', '\\babelsublr{\\texttt{' .. t .. '}}') }
    end
    return { pandoc.RawInline('latex', '\\babelsublr{'), el, pandoc.RawInline('latex', '}') }
  end
  return nil
end

-- Code BLOCKS: wrap the whole block in the LTR `english` language from the
-- OUTSIDE of Pandoc's `Shaded` box, so the block reads left-to-right and
-- left-aligns. Wrapping from outside keeps framed/verbatim balanced.
-- (HTML handles direction via CSS in custom.scss.)
function CodeBlock(el)
  if FORMAT:match('latex') then
    return {
      pandoc.RawBlock('latex', '\\begin{otherlanguage}{english}'),
      el,
      pandoc.RawBlock('latex', '\\end{otherlanguage}'),
    }
  end
  return nil
end

-- Generated tables may mark break points in long words with a zero-width space.
function Str(el)
  if FORMAT:match('latex') and el.text:find(ZWSP, 1, true) then
    local out, rest = pandoc.List(), el.text
    while true do
      local a, b = rest:find(ZWSP, 1, true)
      if not a then break end
      if a > 1 then out:insert(pandoc.Str(rest:sub(1, a - 1))) end
      out:insert(pandoc.RawInline('latex', '\\allowbreak{}'))
      rest = rest:sub(b + 1)
    end
    if rest ~= "" then out:insert(pandoc.Str(rest)) end
    return out
  end
  return nil
end
