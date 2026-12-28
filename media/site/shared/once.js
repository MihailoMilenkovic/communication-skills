// A picture that builds up does it once, when it first comes into view. It waits only here: without
// this script, or for a visitor who asks for less motion, it stands complete from the start.

"use strict";

function watchPictures() {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const seen = new IntersectionObserver(
    (entries) => {
      for (const { isIntersecting, target } of entries) {
        if (!isIntersecting) continue;
        target.classList.replace("waits", "seen");
        target.dispatchEvent(new Event("seen"));
        seen.unobserve(target);
      }
    },
    { threshold: 0.4 },
  );
  for (const picture of document.querySelectorAll("[data-once]")) {
    picture.classList.add("waits");
    seen.observe(picture);
  }
}

watchPictures();
