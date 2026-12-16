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

function Math(el)
  if not quarto.doc.is_format("html") then return nil end
  if not el.text:find("\\term{", 1, true) then return nil end
  local keys = {}
  local tex = transform(el.text, keys)
  local doc = pandoc.Pandoc({ pandoc.Para({ pandoc.Math(el.mathtype, tex) }) })
  local html = pandoc.write(doc, "html", pandoc.WriterOptions({ html_math_method = "mathml" }))
  html = html:gsub("^%s*<p>", ""):gsub("</p>%s*$", "")
  if not html:find("<math", 1, true) then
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
  -- drop the TeX annotation: it would show the internal \boxed form
  html = html:gsub("<annotation.-</annotation>", "")
  return pandoc.RawInline("html", html)
end
