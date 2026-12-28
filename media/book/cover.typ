// The cover of a printed book, laid flat: the back, the spine and the front, with 3 mm of bleed.
// ecmedia.book gives the words and the width of the spine with `--input`.

#let given = sys.inputs
#let bleed = 3mm
#let spine = float(given.spine) * 1mm
#let ink = rgb("#0b1a2c")
#let soft = rgb("#4a5563")
#set document(title: given.title + ": cover", author: given.author)
#set page(width: 296mm + spine, height: 210mm, margin: 0mm, bleed: bleed, fill: rgb(given.ground))
#set text(font: "Noto Sans", fill: ink)

// The front. Its picture is drawn with the bleed on four sides, and stops at the fold.
#place(top + left, dx: 148mm + spine, dy: -bleed, box(width: 148mm + bleed, height: 210mm + 2 * bleed,
  clip: true, place(top + left, dx: -bleed, image(given.front, width: 148mm + 2 * bleed,
    height: 210mm + 2 * bleed, fit: "cover"))))

// The spine reads from the top down, as English books do.
#place(top + left, dx: 148mm, box(width: spine, height: 210mm, align(center + horizon,
  rotate(90deg, reflow: true, box(width: 178mm, {
    set text(size: calc.min(10pt, spine * 0.62), top-edge: "cap-height", bottom-edge: "baseline")
    text(weight: "bold", given.title)
    h(1fr)
    given.author
  })))))

// The back. The lower right corner stays empty, for a barcode of about 50 mm by 30 mm.
#place(top + left, dx: 17mm, dy: 34mm, block(width: 114mm, {
  set par(leading: 0.72em, spacing: 1.2em)
  text(size: 15pt, weight: "bold", given.title)
  v(3mm)
  text(size: 11pt, given.back)
}))
#place(bottom + left, dx: 17mm, dy: -17mm, block(width: 52mm, text(size: 9pt, fill: soft, given.author)))
