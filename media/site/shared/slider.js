// The one slider of both sites. The browser's own input lies over it, unseen, and takes the mouse,
// the touch and the keys; the track and the handle are drawn under it. A script that moves an input
// must send its "input" event, so that the handle follows.

"use strict";

for (const slider of document.querySelectorAll("[data-slider]")) {
  const input = slider.querySelector("input");
  const place = () => {
    const [value, min, max] = [input.value, input.min, input.max].map(Number);
    slider.style.setProperty("--at", (value - min) / (max - min));
  };
  input.addEventListener("input", place);
  place();
}
