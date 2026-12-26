-- theme/heading-box.lua: PDF only. A heading followed directly by a
-- box (callout) could stay alone at the foot of a page: the box moves on when it
-- has no room and LaTeX does not count that as a break after a heading. Ask for
-- room for the heading and the first lines of the box together.
local function is_box(b)
  if not b or b.t ~= 'Div' then return false end
  -- Quarto has already turned a callout into its own node when this filter runs
  if b.attributes['__quarto_custom_type'] == 'Callout' then return true end
  for _, c in ipairs(b.classes) do
    if c:match('^callout') then return true end
  end
  return false
end

function Blocks(blocks)
  if not FORMAT:match('latex') then return nil end
  local out, changed = pandoc.List(), false
  for i, b in ipairs(blocks) do
    if b.t == 'Header' and b.level > 1 and is_box(blocks[i + 1]) then
      out:insert(pandoc.RawBlock('latex', '\\bookneedspace{9\\baselineskip}'))
      changed = true
    end
    out:insert(b)
  end
  if changed then return out end
end
