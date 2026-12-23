-- tables.lua: data tables that screen readers and keyboards can use.
--
-- For every table in an HTML page:
--   * column headers get scope="col";
--   * when every body row starts with a short text label (not a number), the first column becomes
--     row headers, <th scope="row">, so a screen reader names the row as it moves along it. They are
--     styled like ordinary cells (custom-components.scss), so the table looks the same;
--   * the table is wrapped in <div class="table-scroll">, which scrolls sideways on a narrow screen
--     (site-ui-body.html lets the keyboard reach it while it overflows).
--
-- Authors do nothing per table. A table inside a check-yourself question is written out by check.lua
-- before this filter runs and is left as it is.

local MAX_LABEL = 80 -- a longer first cell is a sentence, not a row label

local function is_label(cell)
  if cell.col_span ~= 1 or cell.row_span ~= 1 then return false end
  local text = pandoc.utils.stringify(pandoc.Div(cell.contents))
  return #text <= MAX_LABEL and text:find("[A-Za-z]") ~= nil
end

local function first_column_labels(body)
  if #body.body == 0 then return false end
  for _, row in ipairs(body.body) do
    local first = row.cells[1]
    if first == nil or #row.cells < 2 or not is_label(first) then return false end
  end
  return true
end

function Table(tbl)
  if not FORMAT:match("html") then return nil end

  for _, row in ipairs(tbl.head.rows) do
    for _, cell in ipairs(row.cells) do
      if cell.attr.attributes["scope"] == nil then cell.attr.attributes["scope"] = "col" end
    end
  end

  for _, body in ipairs(tbl.bodies) do
    if body.row_head_columns == 0 and first_column_labels(body) then
      body.row_head_columns = 1
      for _, row in ipairs(body.body) do
        row.cells[1].attr.attributes["scope"] = "row"
      end
    end
  end

  return pandoc.Div({ tbl }, pandoc.Attr("", { "table-scroll" }))
end
