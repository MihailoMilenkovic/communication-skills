// The maths of a site and its references are folded until somebody asks. An address in one of them,
// such as #rule or #ref-3, opens it. The button at the end of the maths closes it and goes back to
// where it was opened.

"use strict";

/** Open every fold around the place that the address names, and go there. */
function openLinked(hash) {
  const target = document.getElementById(hash.slice(1));
  const folds = [];
  for (let at = target; at; at = at.parentElement) if (at.matches("details:not([open])")) folds.push(at);
  if (!folds.length) return;
  folds.forEach((found) => { found.open = true; });
  // A row that is as high as what it shows measures itself again, before the page scrolls there.
  window.dispatchEvent(new Event("resize"));
  target.scrollIntoView({ block: target.matches("details") ? "start" : "center" });
}

for (const button of document.querySelectorAll("[data-close-maths]")) {
  button.addEventListener("click", () => {
    const fold = button.closest("details");
    const way = fold.querySelector("summary");
    fold.open = false;
    way.focus({ preventScroll: true });
    way.scrollIntoView({ block: "center", behavior: "instant" });
  });
}

window.addEventListener("hashchange", () => openLinked(location.hash));
// The address may be the same as before, and then it doesn't change.
document.addEventListener("click", (event) => {
  const link = event.target.closest('a[href^="#"]');
  if (link) openLinked(link.hash);
});
openLinked(location.hash);
