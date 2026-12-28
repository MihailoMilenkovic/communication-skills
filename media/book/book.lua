-- Turn the book's Markdown conventions into Typst calls of template.typ.
-- A `::: miso` block becomes #misobox[...]. A picture's class says how it is set:
--   plate   a full page, #plate(...)
--   sheet   a full page for an old print, #sheet(...); with `cropped`, out to the paper's edges
--   wide    nearly as wide as the paper, where the text puts it, #wide(...)
--   half    half the width of the text, #half(...)
--   here    where the text puts it, for a picture that the next sentence needs
--   float   at the top or the foot of a page nearby, for a tall one that would leave a hole
-- `over="x.svg"` lays our own colour over a scan. It works on `sheet` and `half`.
local figures = ""

function Meta(meta) figures = pandoc.utils.stringify(meta.figures or "") end

function Div(el)
  if not el.classes:includes("miso") then return nil end
  local out = { pandoc.RawBlock("typst", "#misobox[") }
  for _, block in ipairs(el.content) do table.insert(out, block) end
  table.insert(out, pandoc.RawBlock("typst", "]"))
  return out
end

local function call(image, name, middle)
  local out = { pandoc.RawInline("typst", "#" .. name .. '("' .. image.src .. '"' .. middle .. ", [") }
  for _, inline in ipairs(image.caption) do table.insert(out, inline) end
  table.insert(out, pandoc.RawInline("typst", "])"))
  return pandoc.Plain(out)
end

local function placed(image)
  local classes, over = image.classes, image.attributes.over
  local top = over and ', "' .. figures .. "/" .. over .. '"' or ", none"
  if classes:includes("plate") then
    return call(image, "plate", classes:includes("here") and ", placement: none" or "")
  end
  if classes:includes("sheet") then
    return call(image, "sheet", top .. (classes:includes("cropped") and ", cropped: true" or ""))
  end
  if classes:includes("half") then return call(image, "half", top) end
  if classes:includes("wide") then return call(image, "wide", "") end
end

local function para(el)
  local first = el.content[1]
  if #el.content == 1 and first.t == "Image" then return placed(first) end
end

local function figure(el)
  local image = el.content[1] and el.content[1].content and el.content[1].content[1]
  if not image or image.t ~= "Image" then return nil end
  local call_of_it = placed(image)
  if call_of_it then return call_of_it end
  for class, place in pairs({ here = "none", float = "auto" }) do
    if image.classes:includes(class) then
      local set = "#[\n#set figure(placement: " .. place .. ")"
      return { pandoc.RawBlock("typst", set), el, pandoc.RawBlock("typst", "]") }
    end
  end
end

-- Two passes: the folder of the figures has to be known before a picture is set.
return { { Meta = Meta }, { Div = Div, Para = para, Figure = figure } }
