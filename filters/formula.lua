-- formula.lua: colored formulas.
--
-- In math, write \term{a}{...} to color a piece of a formula. The key (a, b, c,
-- d or e) picks one of five palette colors. In the text, write [s]{.term-a} to
-- show the same piece in the same color, so each piece can be explained next
-- to its symbol. Formulas render as native MathML: no script, nothing loaded
-- from outside the site.
--
-- How it works: each \term{key}{expr} becomes \boxed{expr} for the TeX to
-- MathML conversion, and the resulting <menclose> boxes are turned back into
-- <mrow class="term term-key"> in the same order. Do not use \boxed yourself
-- inside a formula that uses \term.
--
-- Screen readers. Two further things happen with no work from authors:
--   1. A name listed in NAMES (SE, MS, between, ...) becomes one <mi> token, so
--      it is not spelled out letter by letter. It stays italic.
--   2. The "**Step 1. In words.**" sentence becomes the alttext of the first
--      display formula in the next .formula block.

---------------------------------------------------------------------------
-- NAMES: letter runs in math that are ONE name, not a product of variables.
-- Add a name here when a formula starts using a new multi-letter name.
-- Never add a product of single-letter variables (bX, mx, xy, ab, ...).
-- A name matches only a whole run of letters, outside \text{...} and the like.
local NAMES = {
  SE = true, SD = true, SS = true, MS = true, df = true,
  between = true, within = true, total = true,
}
---------------------------------------------------------------------------

local KEYS = { a = true, b = true, c = true, d = true, e = true }

-- Replace every \term{key}{expr} with \boxed{expr}; record keys in order.
local function transform(tex, keys)
  local out, pos = {}, 1
  while true do
    local s, e = tex:find("\\term{", pos, true)
    if not s then
      out[#out + 1] = tex:sub(pos)
      break
    end
    out[#out + 1] = tex:sub(pos, s - 1)
    local kend = tex:find("}", e + 1, true)
    if not kend then error("formula.lua: \\term is missing its key: " .. tex) end
    local key = tex:sub(e + 1, kend - 1)
    if not KEYS[key] then
      error("formula.lua: \\term key must be one of a, b, c, d, e; got '" .. key .. "' in: " .. tex)
    end
    if tex:sub(kend + 1, kend + 1) ~= "{" then
      error("formula.lua: write \\term{" .. key .. "}{...} with braces around the piece: " .. tex)
    end
    local depth, i = 1, kend + 2
    while i <= #tex and depth > 0 do
      local ch = tex:sub(i, i)
      if ch == "\\" then
        i = i + 1 -- skip the escaped character
      elseif ch == "{" then
        depth = depth + 1
      elseif ch == "}" then
        depth = depth - 1
      end
      i = i + 1
    end
    if depth ~= 0 then error("formula.lua: unbalanced braces in: " .. tex) end
    local inner = tex:sub(kend + 2, i - 2)
    keys[#keys + 1] = key
    -- the piece may itself contain \term: transform it too (keys stay in source order)
    out[#out + 1] = "\\boxed{" .. transform(inner, keys) .. "}"
    pos = i
  end
  return table.concat(out)
end

-- Commands whose braced argument is words or a label, not math letters.
local VERBATIM = {
  text = true, textrm = true, textit = true, textbf = true, mbox = true,
  mathrm = true, mathit = true, mathbf = true, mathsf = true,
  operatorname = true, begin = true, ["end"] = true,
}

-- Replace each name in NAMES with a placeholder \text{qzname<i>qz}; record the
-- names in found.
local function mark_names(tex, found)
  local out, pos = {}, 1
  while pos <= #tex do
    local cs, ce, cmd = tex:find("^\\(%a+)%*?", pos)
    if cs then
      if VERBATIM[cmd] then
        local _, ge = tex:find("^%s*%b{}", ce + 1)
        ce = ge or ce
      end
      out[#out + 1] = tex:sub(cs, ce)
      pos = ce + 1
    elseif tex:sub(pos, pos) == "\\" then
      out[#out + 1] = tex:sub(pos, pos + 1) -- \, \; \\ and so on
      pos = pos + 2
    else
      local s, e = tex:find("^%a+", pos)
      if s then
        local run = tex:sub(s, e)
        -- x_df without braces means x_d f, so leave it alone
        if NAMES[run] and not tex:sub(1, s - 1):find("[_^]%s*$") then
          found[#found + 1] = run
          out[#out + 1] = "{\\text{qzname" .. #found .. "qz}}"
        else
          out[#out + 1] = run
        end
        pos = e + 1
      else
        out[#out + 1] = tex:sub(pos, pos)
        pos = pos + 1
      end
    end
  end
  return table.concat(out)
end

local function escape(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;"))
end

-- Convert one math element to MathML. Returns nil when Pandoc's own writer can
-- do the job (no \term, no name), unless force is true.
local function render(el, force)
  local colored = el.text:find("\\term{", 1, true) ~= nil
  local keys, names = {}, {}
  local tex = colored and transform(el.text, keys) or el.text
  tex = mark_names(tex, names)
  if not (colored or force or #names > 0) then return nil end
  local doc = pandoc.Pandoc({ pandoc.Para({ pandoc.Math(el.mathtype, tex) }) })
  local html = pandoc.write(doc, "html", pandoc.WriterOptions({ html_math_method = "mathml" }))
  html = html:gsub("^%s*<p>", ""):gsub("</p>%s*$", "")
  if not html:find("<math", 1, true) then
    if not colored then return nil end -- leave bad TeX to Pandoc, which warns
    error("formula.lua: could not convert this formula to MathML: " .. el.text)
  end
  local n = 0
  html = html:gsub('<menclose notation="box">', function()
    n = n + 1
    return '<mrow class="term term-' .. (keys[n] or "a") .. '">'
  end)
  html = html:gsub("</menclose>", "</mrow>")
  if n ~= #keys then
    error("formula.lua: colored " .. n .. " pieces but found " .. #keys .. " \\term commands in: " .. el.text)
  end
  local m = 0
  html = html:gsub('<mtext mathvariant="normal">qzname(%d+)qz</mtext>', function(i)
    m = m + 1
    return '<mi style="font-style:italic">' .. names[tonumber(i)] .. '</mi>'
  end)
  if m ~= #names then
    error("formula.lua: could not keep every name as one token in: " .. el.text)
  end
  if colored then
    -- drop the TeX annotation: it would show the internal \boxed form
    html = html:gsub("<annotation.-</annotation>", "")
  else
    -- keep the annotation, but with the TeX the author wrote
    local source = el.text:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;")
    html = html:gsub('(<annotation encoding="application/x%-tex">).-(</annotation>)',
      function(open, close) return open .. source .. close end)
  end
  return html
end

local function words(para)
  local label = para.content[1]
  if not (label and label.t == "Strong" and pandoc.utils.stringify(label) == "Step 1. In words.") then
    return nil
  end
  local rest = pandoc.List()
  for i = 2, #para.content do rest:insert(para.content[i]) end
  local text = pandoc.utils.stringify(pandoc.Inlines(rest)):gsub("%s+", " "):gsub("^ ", ""):gsub(" $", "")
  if text == "" then return nil end
  if utf8.len(text) > 300 then
    -- cut at a word boundary
    text = text:sub(1, utf8.offset(text, 298) - 1):gsub("%s+%S*$", "") .. "..."
  end
  return text
end

local function add_alttext(div, sentence)
  local done = false
  return div:walk({
    traverse = "topdown",
    Math = function(el)
      if done or el.mathtype ~= "DisplayMath" then return nil end
      done = true
      local html = render(el, true)
      if not html then return nil end
      html = html:gsub("<math ", function()
        return '<math alttext="' .. escape(sentence) .. '" '
      end, 1)
      return pandoc.RawInline("html", html)
    end,
  })
end

-- First pass: give formulas their spoken alternative, in document order.
local function alttext_pass(document)
  if not quarto.doc.is_format("html") then return nil end
  local sentence = nil
  document.blocks = document.blocks:walk({
    traverse = "topdown",
    Header = function() sentence = nil end,
    Para = function(para) sentence = words(para) or sentence end,
    Div = function(div)
      if not div.classes:includes("formula") then return nil end
      local current = sentence
      sentence = nil
      if current then return add_alttext(div, current), false end
    end,
  })
  return document
end

-- Second pass: every remaining formula with a \term or a name.
local function math_pass(el)
  if not quarto.doc.is_format("html") then return nil end
  local html = render(el, false)
  if html then return pandoc.RawInline("html", html) end
end

return {
  { Pandoc = alttext_pass },
  { Math = math_pass },
}
