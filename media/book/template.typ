// The pandoc template of the books: A5 pages, a serif body, sans headings and figures, on white.
// ecmedia.book fills the body with every part, chapter and appendix in order.
//
// An edition is `interior`, the pages for a printer, with 3 mm of bleed, blank pages up to a
// multiple of four and no cover, or `reading`, the cover and then the same pages at trim size.

#let printed = "$edition$" == "interior"
#let bleed = 3mm
// The cover of a reading copy pushes every page of the book on by one.
#let shift = if printed { 0 } else { 1 }
#let folio-of(place) = place.page() - shift

// Greys and not blues for the words, so that a printer uses black ink alone.
#let ink = luma(8%)
#let body-ink = luma(14%)
#let muted = luma(40%)
#let teal = rgb("#0f766e")
#let ember = rgb("#c2410c")
#let sans = ("Noto Sans",)
#let serif = ("TeX Gyre Pagella",)

// True after the last chapter: the references have a plain opening, and no number.
#let in-back = state("in-back", false)

#let horizontalrule = line(start: (25%, 0%), end: (75%, 0%), stroke: 0.5pt + muted)

#set document(title: "$title$", author: "$author$")
// The pages before the first chapter: half-title, blank, title, copyright, contents, and a page to
// start with.
#let front-pages = 6
#set page(
  width: 148mm, height: 210mm,
  bleed: if printed { bleed } else { 0mm },
  binding: if printed { left } else { right },
  margin: (inside: 19mm, outside: 15mm, top: 18mm, bottom: 20mm),
  header: context {
    let folio = folio-of(here())
    let starts = query(heading.where(level: 1)).filter(h => folio-of(h.location()) == folio)
    let over = query(<end>).filter(m => folio-of(m.location()) < folio)
    if starts.len() > 0 or over.len() > 0 or folio <= front-pages { return }
    let before = query(heading.where(level: 1).before(here()))
    if before.len() == 0 { return }
    set text(font: sans, size: 7pt, fill: muted, tracking: 0.04em)
    if calc.even(folio) { upper(before.last().body) } else { align(right, upper(before.last().body)) }
  },
  footer: context {
    let folio = folio-of(here())
    let starts = query(heading.where(level: 1)).filter(h => folio-of(h.location()) == folio)
    let over = query(<end>).filter(m => folio-of(m.location()) < folio)
    if starts.len() > 0 or over.len() > 0 or folio <= front-pages { return }
    set text(font: sans, size: 7.5pt, fill: muted)
    if calc.even(folio) { str(folio) } else { align(right, str(folio)) }
  },
)
#set text(font: serif, size: 11pt, fill: body-ink, lang: "en", hyphenate: true)
#set par(justify: true, leading: 0.78em, spacing: 1.15em, first-line-indent: 0em)
#set image(width: 100%)

// A chapter opens on a new page: its number, its title, a thin rule and then the text. Most
// openings have a picture beside the title, and the rule is under it. `openers` names the file of
// each: a drawing across the whole width, whose left half is empty, or an old print or a photograph
// in the upper right corner. Without a picture the rule comes straight after the title. The sources
// have a plain opening.
#let openers = $openers$
#let band-height = 88mm
#let inside-margin = 19mm
#let outside-margin = 15mm
// From the text block's left edge back to the paper's: the inside margin on a right-hand page.
#let bleed-left() = if calc.odd(folio-of(here())) { inside-margin } else { outside-margin }
// Nothing that a reader needs may lie nearer to the fold than this, or it disappears in the binding.
#let fold-gap = 12mm
// From the text block's left edge to a picture that starts `start` from the paper's left edge. The
// build fails when a picture `wide` wide would reach into the fold.
#let shift-to(start, wide) = {
  let odd = calc.odd(folio-of(here()))
  let gap = if odd { start } else { 148mm - start - wide }
  assert(gap >= fold-gap - 0.01mm, message: "a picture on page " + str(folio-of(here())) +
    " is only " + repr(gap) + " from the fold")
  start - bleed-left()
}
// Where a picture starts that is centred between the fold and the outer edge of the paper.
#let clear-of-fold(wide) = {
  let outer-gap = 4mm
  let spare = 148mm - fold-gap - outer-gap - wide
  spare / 2 + if calc.odd(folio-of(here())) { fold-gap } else { outer-gap }
}
#set heading(numbering: "1")
#show heading.where(level: 1): it => {
  pagebreak(weak: true)
  let n = counter(heading).get().first()
  if in-back.get() {
    block(text(font: sans, size: 20pt, fill: ink, weight: "bold", it.body))
    v(1mm)
  } else if it.numbering == none {
    // An interlude: a short story between two chapters, under a rule.
    block(above: 0mm, below: 6mm, width: 100%, stroke: (top: 3pt + rgb("#ff6b35")), inset: (top: 4mm),
      text(font: sans, size: 17pt, fill: ink, weight: "bold", hyphenate: false, it.body))
  } else {
    let picture = openers.at(str(n), default: none)
    if picture != none {
      context if picture.ends-with(".svg") {
        let wide = 74mm
        place(top + left, dx: shift-to(bleed-left() + 47mm, wide), dy: -12mm,
          image(picture, width: wide))
      } else {
        // On a right-hand page it runs off the paper at the top and the side, and on a left-hand one
        // it stops before the fold.
        let odd = calc.odd(folio-of(here()))
        let (start, wide) = if odd { (80mm, 68mm + bleed) } else { (74mm, 62mm) }
        place(top + left, dx: shift-to(start, wide), dy: -18mm - bleed,
          image(picture, width: wide, height: band-height + bleed, fit: "cover"))
      }
    }
    let title = {
      set par(justify: false, leading: 0.42em)
      text(font: sans, size: 19pt, fill: ink, weight: "bold", hyphenate: false, it.body)
    }
    context place(top + left, dy: -18mm, {
      let part = query(<part-start>).filter(m => m.value.chapter == n)
      if part.len() > 0 {
        place(top + left, dy: 11mm,
          text(font: sans, size: 8.5pt, fill: teal, weight: "bold", part.first().value.title))
      }
      place(top + left, dy: 18mm,
        text(font: sans, size: 8.5pt, fill: ember, weight: "bold", tracking: 0.12em,
          "CHAPTER " + str(n)))
      // A title with nothing beside it has the whole width.
      place(top + left, dy: 25mm, block(width: if picture == none { 100% } else { 58mm }, title))
    })
    if picture == none {
      hide(block(above: 0mm, below: 0mm, inset: (top: 7mm), width: 100%, title))
      v(5mm)
    } else {
      v(band-height - 18mm + 1.5mm)
    }
    line(length: 100%, stroke: 0.6pt + muted)
    v(3mm)
  }
}
#show heading.where(level: 2): it => {

  block(sticky: true, text(font: sans, size: 11pt, fill: ink, weight: "bold", it.body))
  v(0.5mm)
}
#show heading.where(level: 3): it => block(sticky: true,
  text(font: sans, size: 9.5pt, fill: teal, weight: "bold", it.body))

// No figure has a number: the text never refers to one by it.
#set figure(numbering: none, gap: 2.5mm)
#show figure: set block(breakable: false)
// Let a figure float to the top or bottom of a page, so a tall one leaves no hole in the text.
#set figure(placement: none)
// A table stays where the text puts it, under its heading and lead-in.
#show figure.where(kind: table): set figure(placement: none)
#show figure.where(kind: image): set block(above: 5mm, below: 5mm)
#show figure.caption.where(kind: image): set text(font: sans, size: 7.6pt, fill: muted)
#show figure.caption.where(kind: image): set par(justify: false, leading: 0.5em)
#show figure.caption.where(kind: image): set align(left)
#show figure.caption: it => it.body
#show figure.where(kind: table): set figure.caption(position: top)
#set table(inset: (x: 4pt, y: 4pt), stroke: none)
#show table.cell: set align(left)
#show table: set text(font: sans, size: 7.6pt)
#show table: set par(justify: false, leading: 0.45em)
#show table.cell.where(y: 0): set text(weight: "bold", fill: ink)
#show table.hline: set table.hline(stroke: 0.6pt + muted)

// The chapter's one idea, set apart.
#show quote.where(block: true): it => block(
  width: 100%, inset: (left: 4mm, y: 2mm), above: 4mm, below: 4mm,
  stroke: (left: 2.2pt + teal),
  text(font: sans, size: 10pt, fill: ink, it.body),
)
#show raw.where(block: true): it => block(width: 100%, fill: rgb("#f1f5f9"), inset: 3mm, radius: 2pt,
  text(size: 7.5pt, it))
// The small number of a reference in the text, which leads to its entry.
#let cited(n) = {
  sym.wj
  box[#metadata(n) <cited>#link(label("reference-" + str(n)),
    super(typographic: false, size: 0.62em, baseline: -0.5em, text(font: sans, fill: muted, "[" + str(n) + "]")))]
}
// An entry of the list at the end, with links back to the pages that cite it.
#let reference(n, body) = {
  set par(justify: false, leading: 0.52em)
  [#block(below: 2.3mm, grid(columns: (8mm, 1fr), text(font: sans, size: 0.9em, fill: muted, "[" + str(n) + "]"), {
    body.children.filter(c => c != parbreak()).join()
    h(0.5em)
    context {
      let places = query(<cited>).filter(m => m.value == n).map(m => m.location())
      let pages = places.map(folio-of).dedup()
      text(font: sans, size: 0.85em, fill: muted, if pages.len() > 1 [pages ] else [page ])
      pages.map(p => link(places.find(l => folio-of(l) == p), text(font: sans, size: 0.85em, str(p)))).join(", ")
    }
  })) #label("reference-" + str(n))]
}
#show link: it => text(fill: teal, it)
#show strong: set text(fill: ink)

// A picture that takes a whole page, with its caption under it.
#let plate(source, caption, placement: auto) = figure(placement: placement, kind: image, supplement: "Figure",
  block(width: 100%, height: 172mm, {
    set align(left)
    v(1fr)
    image(source, width: 100%)
    if caption != [] {
      v(4mm)
      set text(font: sans, size: 7.8pt, fill: muted)
      set par(justify: false, leading: 0.5em)
      caption
    }
    v(1fr)
  }))

// An old print on a whole page, over its caption, shown whole, or `cropped`: then it runs off the
// paper at the top and the outer edge. `over` is our own colour, laid on top.
#let sheet(source, over, cropped: false, caption) = figure(placement: none, kind: image, supplement: none,
  context block(width: 100%, height: 172mm, {
    let natural = measure(image(source, width: auto))
    let shape = natural.height / natural.width
    let odd = calc.odd(folio-of(here()))
    let wide = if cropped { 148mm - fold-gap + bleed } else { calc.min(170mm / shape, 132mm) }
    let start = if not cropped { clear-of-fold(wide) } else if odd { fold-gap } else { -bleed }
    let tall = wide * shape
    for layer in (source, over).filter(l => l != none) {
      place(top + left, dx: shift-to(start, wide), dy: -18mm + if cropped { -bleed } else { 8mm },
        image(layer, width: wide, height: tall))
    }
    set align(left + bottom)
    set text(font: sans, size: 7.8pt, fill: muted)
    set par(justify: false, leading: 0.5em)
    caption
  }))

// A picture nearly as wide as the paper, over its caption, where the text puts it.
#let wide(source, caption) = figure(placement: none, kind: image, supplement: none,
  context block(width: 100%, {
    set align(left)
    let across = 132mm
    move(dx: shift-to(clear-of-fold(across), across), box(width: 114mm, image(source, width: across)))
    v(3mm)
    set text(font: sans, size: 7.8pt, fill: muted)
    set par(justify: false, leading: 0.5em)
    caption
  }))

// A picture at half the width of the text, with our own colour laid on top of it.
#let half(source, over, caption) = figure(placement: none, kind: image, supplement: none, {
  block(width: 58%, {
    image(source)
    if over != none { place(top + left, image(over)) }
  })
  v(2mm)
  set align(left)
  set text(font: sans, size: 7.6pt, fill: muted)
  set par(justify: false, leading: 0.5em)
  caption
})

// What a chapter comes to, in two lines. `pairs` has, for each chapter, a label and a line,
// twice, and what the second line is: `plain`, `badly` or `better`, which decides the colours. The one
// who speaks is orange and the one who hears is green, as on the cover.
#let pairs = $pairs$
#let two-lines(pair, size, gap) = {
  let (first-label, first, second-label, second, end) = pair
  let (one, other) = (plain: (teal, muted), badly: (teal, ember), better: (ember, teal)).at(end)
  let label(words, fill) = box(inset: (top: 0.13em), text(size: size - 1.4pt, fill: fill, weight: "bold", tracking: 0.05em, words))
  set text(font: sans, size: size, fill: ink, hyphenate: false)
  set par(justify: false, leading: 0.5em)
  grid(columns: (22mm, 1fr), row-gutter: gap, align: left + top,
    label(first-label, one), first, label(second-label, other), second)
}

// The two lines after a chapter: at the foot of its last page, or closer to the text when there would
// be more than a third of a page between them. The build fails when
// they'd stand on a page of their own.
#let closing(n) = context {
  let below = here().position().y
  assert(below > 30mm, message: "the two lines of chapter " + str(n) + " stand alone")
  v(4mm, weak: true)
  if below < 127mm { v(10mm) } else { v(4mm); v(1fr) }
  block(above: 0mm, below: 0mm, width: 100%, breakable: false, stroke: (top: 0.6pt + muted), inset: (top: 3mm),
    two-lines(pairs.at(str(n)), 9pt, 2.2mm))
}

// A drawing over two pages that lie side by side, from edge to edge. It has to start on the left.
#let spread(source) = {
  pagebreak(weak: true)
  context assert(calc.even(folio-of(here())), message: "the spread starts on a right-hand page")
  for side in (0, 1) {
    page(margin: 0mm, header: none, footer: none, place(top + left, dx: -148mm * side,
      image(source, width: 296mm)))
  }
}

// The running example: the note for the cat-sitter, fixed one question at a time.
#let misobox(body) = block(width: 100%, fill: rgb("#fdf6e7"), inset: 4mm, radius: 3pt, above: 5mm,
  breakable: false, {
  text(font: sans, size: 8pt, weight: "bold", fill: rgb("#b45309"), tracking: 0.1em, "THE NOTE ABOUT MISO")
  v(1mm)
  body
})

// Where a part starts: the name of the part, for the contents and for the band of its first chapter.
#let part-start(chapter, title) = [#metadata((chapter: chapter, title: title)) <part-start>]

// What a chapter is about, for the line under its title in the contents.
#let subject(chapter, body) = [#metadata((chapter: chapter, body: body)) <subject>]

// The cover of a reading copy: its picture is drawn with the bleed, which falls off the page.
#if not printed {
  page(header: none, footer: none, margin: 0mm,
    place(top + left, dx: -bleed, dy: -bleed,
      image("$figures$/cover.svg", width: 148mm + 2 * bleed, height: 210mm + 2 * bleed,
        fit: "cover", alt: "$title$")))
}

// The front matter. Half-title, and a blank page behind it.
#page({
  v(48mm)
  text(font: sans, size: 15pt, fill: ink, weight: "bold", "$title$")
})
#page([])
// The title page.
#page({
  v(38mm)
  set par(justify: false, leading: 0.45em)
  text(font: sans, size: 30pt, fill: ink, weight: "bold", hyphenate: false, "$title$")
  v(3mm)
  block(width: 78mm, text(font: sans, size: 11.5pt, fill: muted, "$subtitle$"))
  v(1fr)
  text(font: sans, size: 12pt, fill: ink, weight: "bold", "$author$")
  v(8mm)
})
// The copyright page.
#page({
  v(1fr)
  set text(font: sans, size: 7.8pt, fill: body-ink)
  set par(justify: false, leading: 0.6em, spacing: 1.1em)
  [Copyright © 2026 $holder$. You may copy and share this book for free. You may not sell it or change it. Licence: CC BY-NC-ND 4.0, creativecommons.org/licenses/by-nc-nd/4.0. The old pictures and the map data have the terms below.]
  parbreak()
  [Claude is an AI from Anthropic. It found the stories, wrote the text and made the drawings.]
  $for(credits)$
  parbreak()
  [$credits$]
  $endfor$
})
// The contents.
#page({
  // A book with many entries gets a little less room between them, so that they fit a page.
  context {
  let count = query(heading.where(level: 1)).len()
  let room = if count > 20 { 0.82 } else { 1.18 }
  set text(font: sans, size: 8.7pt)
  set par(leading: 0.6em)
  show outline.entry: it => {
    let number = counter(heading).at(it.element.location()).first()
    let part = query(<part-start>).filter(m => m.value.chapter == number)
    let numbered = it.element.numbering != none and it.prefix() != none and it.prefix() == [#number]
    let entry = link(it.element.location(), text(fill: ink, it.indented(it.prefix(), {
      it.body()
      [ ]
      box(width: 1fr, repeat[.])
      [ ]
      str(folio-of(it.element.location()))
    })))
    if part.len() > 0 and numbered {
      block(above: 2.6mm * room, below: 1.3mm * room, text(size: 8.5pt, weight: "bold", fill: ember, part.first().value.title))
    }
    if it.element.numbering != none { block(above: 1.2mm * room, below: 0mm, entry) }
    else if it.element.body == [Sources] { block(above: 2.2mm * room, below: 0mm, entry) }
    else { block(above: 2.2mm * room, below: 0mm, text(size: 8.4pt, style: "italic", entry)) }
    let about = query(<subject>).filter(m => m.value.chapter == number)
    if about.len() > 0 and numbered {
      block(above: 0.95mm * room, below: 0mm, inset: (left: 5mm),
        text(size: 7.3pt, fill: muted, about.first().value.body))
    }
  }
  text(size: 17pt, weight: "bold", fill: ink, "Contents")
  outline(title: none, indent: 0mm, target: heading.where(level: 1))
  }
})

$body$

#[#metadata(none) <end>]
// Blank pages up to a multiple of four, because a printer folds the paper twice.
#if printed {
  context {
    let written = folio-of(query(<end>).first().location())
    for _ in range(calc.rem(4 - calc.rem(written, 4), 4)) { page([]) }
  }
}
#context [#metadata(counter(page).final().first()) <pages>]
