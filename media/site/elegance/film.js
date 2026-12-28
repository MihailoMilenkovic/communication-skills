// A short film without sound plays while it is in view. The controls stop it. It waits for a click
// without this script, and for a visitor who asks for less motion.

"use strict";

function playInView() {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  // The films that stop because they went out of view, and not because a visitor stopped them.
  const left = new Set();
  const seen = new IntersectionObserver(
    (entries) => {
      for (const { isIntersecting, target } of entries) {
        // A film that a visitor stopped stays stopped.
        if (isIntersecting && !target.dataset.stopped) target.play().catch(() => {});
        else if (!isIntersecting && !target.paused) {
          left.add(target);
          target.pause();
        }
      }
    },
    { threshold: 0.4 },
  );
  for (const film of document.querySelectorAll("video[data-film]")) {
    film.addEventListener("pause", () => {
      if (!left.delete(film)) film.dataset.stopped = "yes";
    });
    film.addEventListener("play", () => delete film.dataset.stopped);
    seen.observe(film);
  }
}

playInView();
