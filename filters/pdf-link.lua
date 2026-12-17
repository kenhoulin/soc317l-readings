-- pdf-link.lua: adds a "Download this page as PDF" icon link to every chapter and
-- exercise page. The PDF itself is made after the render by tools/make_pdfs.py and sits
-- next to the HTML page with the same name. Authors do nothing per page.
-- CSS (position at the top right, focus state, hidden in print) is in custom.scss.

local ICON = '<svg class="pdf-download-icon" aria-hidden="true" focusable="false" ' ..
  'width="18" height="18" viewBox="0 0 16 16" fill="currentColor">' ..
  '<path d="M.5 9.9a.5.5 0 0 1 .5.5v2.5a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-2.5a.5.5 0 0 1 1 0v2.5a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2v-2.5a.5.5 0 0 1 .5-.5"/>' ..
  '<path d="M7.646 11.854a.5.5 0 0 0 .708 0l3-3a.5.5 0 0 0-.708-.708L8.5 10.293V1.5a.5.5 0 0 0-1 0v8.793L5.354 8.146a.5.5 0 1 0-.708.708z"/></svg>'

function Pandoc(doc)
  if not quarto.doc.is_format("html") then return nil end
  local input = quarto.doc.input_file
  if not input then return nil end
  input = input:gsub("\\", "/")
  local dir, stem = input:match("([^/]+)/([^/]+)%.qmd$")
  if not (dir == "chapters" or dir == "exercises") then return nil end
  if stem:sub(1, 1) == "_" then return nil end
  local link = string.format(
    '<a class="pdf-download" href="%s.pdf" download aria-label="Download this page as PDF" title="Download this page as PDF">%s<span class="pdf-download-text">PDF</span></a>',
    stem, ICON)
  table.insert(doc.blocks, 1, pandoc.RawBlock("html", link))
  return doc
end
