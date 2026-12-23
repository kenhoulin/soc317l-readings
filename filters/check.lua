-- Turns ::: {.check type="mc" answer="2"} ... ::: into an accessible quiz widget.
-- Syntax (see README.md):
--   type="mc"  answer="N"        options = first list in the div (1-based answer)
--   type="tf"  answer="true"     no list needed
--   type="num" answer="2.5" tolerance="0.001"
--              unit="percent" lets the reader type a % sign. Without unit, a question that asks "what percent"
--              counts as percent; on every other numeric item a % sign is refused, not graded.
-- Runs at post-quarto (_quarto.yml), after shortcodes are filled in: before that, {{< var >}} inside a
-- question came out empty.
-- An inner ::: {.explain} div holds the explanation shown after checking.
-- The question's opening paragraphs become the <legend>. A table, list or figure in the question, and
-- anything after it, goes into a block under the legend (a legend may hold only phrasing content), which
-- the fieldset points to with aria-describedby.

local counter = 0

local function html_of(blocks)
  if #blocks == 0 then return "" end
  return pandoc.write(pandoc.Pandoc(blocks), "html", pandoc.WriterOptions({ html_math_method = "mathml" }))
end

local function esc(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;"))
end

function Div(el)
  if not el.classes:includes("check") then return nil end
  if not FORMAT:match("html") then return nil end

  counter = counter + 1
  local id = "cy-" .. counter
  local qtype = el.attributes["type"] or "mc"
  local answer = el.attributes["answer"]
  if answer == nil then
    error("check block " .. counter .. " has no answer attribute")
  end
  local tol = el.attributes["tolerance"] or "0"

  local question, more, options, explain = {}, {}, nil, {}
  for _, b in ipairs(el.content) do
    if b.t == "Div" and (b.classes:includes("explain")) then
      explain = b.content
    elseif (b.t == "BulletList" or b.t == "OrderedList") and options == nil and qtype == "mc" then
      options = b
    elseif (b.t == "Para" or b.t == "Plain") and #more == 0 then
      question[#question + 1] = b
    else
      more[#more + 1] = b
    end
  end
  if #question == 0 then question, more = more, {} end  -- no opening paragraph: keep everything in the legend

  local out = {}
  local function add(s) out[#out + 1] = s end

  local unit = el.attributes["unit"]
  if unit == nil and qtype == "num" then
    local asked = pandoc.utils.stringify(pandoc.Div(question)):lower()
    if asked:find("what percent") then unit = "percent" end
  end
  local unit_attr = unit and string.format(' data-unit="%s"', esc(unit)) or ""

  add(string.format('<div class="check-yourself" data-type="%s" data-answer="%s" data-tolerance="%s"%s id="%s">',
    esc(qtype), esc(answer), esc(tol), unit_attr, id))
  if #more > 0 then
    add(string.format('<fieldset class="cy-fieldset" aria-describedby="%s-more">', id))
  else
    add('<fieldset class="cy-fieldset">')
  end
  -- legend may hold only phrasing content, so paragraphs become spans
  local qhtml = html_of(question):gsub('<p>', '<span class="cy-p">'):gsub('</p>', '</span>')
  add('<legend class="cy-question">' .. qhtml .. '</legend>')
  if #more > 0 then
    add(string.format('<div class="cy-more" id="%s-more">%s</div>', id, html_of(more)))
  end

  if qtype == "mc" then
    if options == nil then error("mc check block " .. counter .. " needs a list of options") end
    add('<div class="cy-options">')
    for i, item in ipairs(options.content) do
      local text = pandoc.utils.stringify(pandoc.Div(item))
      add(string.format('<label class="cy-option"><input type="radio" name="%s" value="%d"> <span>%s</span></label>',
        id, i, esc(text)))
    end
    add('</div>')
  elseif qtype == "tf" then
    add('<div class="cy-options">')
    add(string.format('<label class="cy-option"><input type="radio" name="%s" value="true"> <span>True</span></label>', id))
    add(string.format('<label class="cy-option"><input type="radio" name="%s" value="false"> <span>False</span></label>', id))
    add('</div>')
  elseif qtype == "num" then
    add(string.format('<div class="cy-numeric"><label for="%s-input">Your answer</label> <input type="text" inputmode="decimal" autocomplete="off" id="%s-input" class="cy-input"></div>', id, id))
  else
    error("unknown check type: " .. qtype)
  end

  add('<button type="button" class="cy-button btn btn-primary">Check answer</button>')
  -- One live region holds the verdict and the explanation, so a screen reader hears both.
  add('<div class="cy-result" role="status" aria-live="polite">')
  add('<div class="cy-feedback"></div>')
  add('<div class="cy-explain" hidden>' .. html_of(explain) .. '</div>')
  add('</div>')
  add('</fieldset>')
  add('<noscript><p class="cy-noscript">This question needs JavaScript to check your answer. The answers and explanations are at the end of the PDF of this page.</p></noscript>')
  add('</div>')

  quarto.doc.add_html_dependency({
    name = "check-yourself",
    version = "1.3.0",  -- bump when check-yourself.js/.css change: the folder name busts browser caches
    scripts = { { path = "check-yourself.js", attribs = { defer = "defer" } } },
    stylesheets = { "check-yourself.css" },
  })

  return pandoc.RawBlock("html", table.concat(out, "\n"))
end
