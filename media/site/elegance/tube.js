// Harry Beck's step, as it happens. The map of the city stays, an arrow grows out of it, and a copy of
// the map lifts off, glides along the arrow and becomes Beck's on the way. The visitor sees what
// changes, and that the order of the stops doesn't. It runs once, when it first comes into view
// (once.js).

"use strict";

// When the copy sets off, after the arrow, and how long it takes.
const REST_MS = 1100;
const TURN_MS = 1900;
// How far it rises on the way, in the units of Beck's map.
const RISE = 34;

function transform(figure) {
  const [city, becks] = figure.querySelectorAll("[data-map] svg");
  const numbers = (text) => text.match(/-?[\d.]+/g).map(Number);
  const pairs = (list) => list.reduce((all, x, i) => (i % 2 ? all : [...all, [x, list[i + 1]]]), []);
  const places = (node) => (node.matches("path") ? pairs(numbers(node.getAttribute("d"))) : [[node.cx.baseVal.value, node.cy.baseVal.value]]);
  const wide = (node) => Number(node.getAttribute("stroke-width"));

  /** Each line and stop of the city, where it stands in the units of Beck's map, and what it becomes. */
  function moves() {
    const across = becks.getScreenCTM().inverse().multiply(city.getScreenCTM());
    const nodes = [...becks.querySelectorAll("path, circle")];
    return [...city.querySelectorAll("path, circle")].map((from, i) => {
      const to = nodes[i];
      return {
        node: to,
        letters: to.getAttribute("d")?.match(/[A-Z]/g),
        from: places(from).map(([x, y]) => [across.a * x + across.e, across.d * y + across.f]),
        to: places(to),
        line: [wide(from) * across.a, wide(to)],
        size: to.matches("circle") ? [from.r.baseVal.value * across.a, to.r.baseVal.value] : null,
      };
    });
  }

  const mix = ([from, to], share) => from + (to - from) * share;

  function draw(all, share) {
    const rise = RISE * Math.sin(Math.PI * share);
    for (const { node, letters, from, to, line, size } of all) {
      const now = to.map(([x, y], i) => [mix([from[i][0], x], share).toFixed(1), (mix([from[i][1], y], share) - rise).toFixed(1)]);
      node.setAttribute("stroke-width", mix(line, share));
      if (size) {
        node.setAttribute("r", mix(size, share));
        node.setAttribute("cx", now[0][0]);
        node.setAttribute("cy", now[0][1]);
      } else {
        // One place after the M, and three after each C.
        node.setAttribute("d", letters.map((letter, i) => letter + (i ? now.slice(3 * i - 2, 3 * i + 1) : [now[0]]).join(" ")).join(""));
      }
    }
  }

  figure.addEventListener("seen", () => {
    const all = moves();
    let start = 0;
    draw(all, 0);
    requestAnimationFrame(function frame(now) {
      start ||= now;
      const time = Math.min(1, Math.max(0, (now - start - REST_MS) / TURN_MS));
      // It starts and ends gently.
      draw(all, time ** 3 * (10 - 15 * time + 6 * time ** 2));
      if (time < 1) requestAnimationFrame(frame);
    });
  }, { once: true });
}

document.querySelectorAll(".network[data-once]").forEach(transform);
