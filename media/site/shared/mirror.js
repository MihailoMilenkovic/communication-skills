// The design of a website shows the visitor's own screen, at the stop where they are. That screen
// shows the design too, with the screen in it, and so on until it is too small to see.
//
// Each level is a copy of what stands around the design, as large as the window, made small. A scroll
// or the mouse only moves the few parts of each copy that move on the page, and only while the design
// is in view. Nothing is set on the outermost copy for the others to inherit: the browser would work
// out the style of every element in every copy again.

"use strict";

// A screen narrower than this is a dot.
const SMALLEST_SCREEN_PX = 5;

/** Take from `copy` what a small picture doesn't need, or what would act like the original. */
function still(copy) {
  // The screen is empty, also when it was full on the page: the next level goes into it.
  copy.querySelector("[data-mirror]")?.replaceChildren();
  for (const node of [copy, ...copy.querySelectorAll("[id]")]) node.removeAttribute("id");
  // Of the examples above it, only the one that shows.
  copy.querySelectorAll("[data-slide][inert]").forEach((node) => node.remove());
  // What a visitor can open stays closed, so the long maths isn't copied too.
  copy.querySelectorAll("details").forEach((node) => { node.open = false; });
  copy.querySelectorAll("details > :not(summary)").forEach((node) => node.remove());
  for (const film of copy.querySelectorAll("video")) {
    const picture = new Image();
    picture.src = film.poster;
    film.replaceWith(picture);
  }
  // The row draws the example that shows where it belongs, and in the copy it's the only one.
  copy.querySelectorAll("[data-slide]").forEach((slide) => { slide.style.translate = ""; });
  copy.querySelectorAll("img").forEach((img) => { img.loading = "eager"; });
  // A drawing that builds up stands complete in a copy.
  copy.querySelectorAll("[data-once]").forEach((node) => {
    node.removeAttribute("data-once");
    node.classList.remove("waits", "seen");
  });
  return copy;
}

function mirror(place) {
  const row = place.closest("[data-strip]");
  const slides = [...row.children];
  // `data-mirror` names what stands around the design on this page.
  const originals = [...document.querySelectorAll(place.dataset.mirror)];
  // What moves, for each level: the copies of the originals, those of the row's parts, and the mouse.
  let levels = [];
  let started = false;
  let example = null;
  let frame = 0;
  let inView = false;
  let mouse = null;
  let filling = 0;

  /** Copy the page once. Its own mirror is the empty place for the next level. */
  function screen() {
    const glass = document.createElement("div");
    glass.className = "glass";
    const copies = originals.map((original) => {
      const copy = original.cloneNode(true);
      // The wall of an example belongs to its id, which a copy can't have.
      const walls = [...original.querySelectorAll("[data-slide]")];
      copy.querySelectorAll("[data-slide]").forEach((slide, n) => {
        const style = getComputedStyle(walls[n]);
        for (const name of ["--wall", "--rise", "--fall"]) slide.style.setProperty(name, style.getPropertyValue(name));
      });
      still(copy);
      copy.classList.add("copied");
      glass.append(copy);
      return copy;
    });
    const strip = glass.querySelector("[data-mirror]").closest("[data-strip]");
    glass.insertAdjacentHTML("beforeend", '<svg class="pointer" viewBox="0 0 24 24"><path d="M4 2l15 11-7 1 4 7-3 1.5-4-7-5 5z"/></svg>');
    return { glass, copies, strip, parts: [...strip.children], pointer: glass.lastElementChild };
  }

  /** Put as many screens into each other as can be seen, each when the page has a moment. */
  async function fill() {
    const mine = ++filling;
    example = document.querySelector("[data-slide]:not([inert])");
    const made = [];
    let outer = null;
    let into = null;
    const smaller = place.offsetWidth / window.innerWidth;
    for (let wide = place.offsetWidth; wide > SMALLEST_SCREEN_PX; wide *= smaller) {
      await new Promise((then) => (window.requestIdleCallback ? requestIdleCallback(then, { timeout: 300 }) : setTimeout(then, 0)));
      // The window has changed again, or the visitor went to another example.
      if (mine !== filling) return;
      const level = screen();
      if (into) into.append(level.glass);
      else outer = level.glass;
      into = level.glass.querySelector("[data-mirror]");
      made.push(level);
    }
    // The sizes only change with the window.
    const widths = originals.map((original) => original.getBoundingClientRect().width);
    const [height, top] = [row.getBoundingClientRect().height, getComputedStyle(row).paddingTop];
    const wide = slides[0].getBoundingClientRect().width;
    for (const { copies, strip, parts } of made) {
      copies.forEach((copy, i) => { copy.style.width = `${widths[i]}px`; });
      strip.style.height = `${height}px`;
      for (const part of parts) part.style.cssText = `position: absolute; left: 0; top: ${top}; width: ${wide}px`;
    }
    levels = made;
    follow();
    place.replaceChildren(...(outer ? [outer] : []));
  }

  /** Put the moving parts of every copy where they are on the page. */
  function follow() {
    frame = 0;
    const places = originals.map((original) => original.getBoundingClientRect());
    const left = row.getBoundingClientRect().left;
    const parts = slides.map((slide) => slide.getBoundingClientRect().left - left);
    for (const level of levels) {
      level.copies.forEach((copy, i) => { copy.style.translate = `${places[i].left}px ${places[i].top}px`; });
      level.parts.forEach((part, i) => { part.style.translate = `${parts[i]}px`; });
      if (mouse) level.pointer.style.translate = `${mouse.x}px ${mouse.y}px`;
    }
  }

  const soon = () => {
    if (inView && !frame) frame = requestAnimationFrame(follow);
  };

  /** The place keeps the shape of the window, inside the frame that the design leaves for it. */
  function resize() {
    const frame = place.parentElement;
    const fit = Math.min((frame.offsetWidth * 0.3) / window.innerWidth, (frame.offsetHeight * 0.3333) / window.innerHeight);
    place.style.width = `${window.innerWidth * fit}px`;
    place.style.height = `${window.innerHeight * fit}px`;
    place.style.setProperty("--small", fit);
    place.style.setProperty("--window-width", `${window.innerWidth}px`);
    place.style.setProperty("--window-height", `${window.innerHeight}px`);
    fill();
  }

  function start() {
    started = true;
    resize();
    window.addEventListener("scroll", soon, { passive: true });
    row.addEventListener("turn", soon);
    window.addEventListener("resize", resize);
    window.addEventListener("pointermove", (event) => {
      if (event.pointerType !== "mouse") return;
      mouse = { x: event.clientX, y: event.clientY };
      soon();
    }, { passive: true });
  }

  // Nothing is copied before the visitor comes near, and again only for another example above it.
  const near = new IntersectionObserver(([{ isIntersecting }]) => {
    if (!isIntersecting) return;
    if (!started) start();
    else if (example?.inert) resize();
  }, { rootMargin: "100% 0px" });
  near.observe(row);
  new IntersectionObserver(([{ isIntersecting }]) => {
    inView = isIntersecting;
    soon();
  }).observe(place);
}

document.querySelectorAll("[data-mirror]").forEach(mirror);
