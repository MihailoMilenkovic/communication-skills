// The Fix it button of each example swaps the picture and shows what to do, in its own example
// only; a second press puts the example back.

"use strict";

for (const example of document.querySelectorAll("[data-example]")) {
  const button = example.querySelector("[data-fix]");
  button.addEventListener("click", () => {
    const fixed = example.classList.toggle("is-fixed");
    // From the first press on, a picture fades in; before it, nothing on the page waits.
    example.classList.add("used");
    for (const part of example.querySelectorAll("[data-when]")) {
      part.hidden = (part.dataset.when === "after") !== fixed;
    }
    button.textContent = fixed ? "Undo" : "Fix it";
    button.classList.toggle("main", !fixed);
  });
}
