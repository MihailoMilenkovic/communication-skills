// The rebuilt table of the elements. The build computes every number (ecmedia.site.elements); this
// script draws the table for the number of directions that the visitor picks.

"use strict";

const DATA = JSON.parse(document.querySelector("#table-data").textContent);
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;

/** Call `show` with the handle's place, now and at each move. */
function follow(slider, show) {
  slider.addEventListener("input", () => show(Number(slider.value)));
  show(Number(slider.value));
}

// The colors of a cell: far below the average, at the average, and far above it.
const LOW = [23, 117, 122];
const MIDDLE = [251, 246, 234];
const HIGH = [255, 107, 53];
const SHARPEN_MS = 250;

/** Draw a table of bytes, 0 to 255, one pixel for each cell; the style sheet makes it large. */
function paint(canvas, levels) {
  const { columns, rows } = DATA;
  canvas.width = columns;
  canvas.height = rows;
  const context = canvas.getContext("2d");
  const image = context.createImageData(columns, rows);
  levels.forEach((level, i) => {
    const far = level / 127.5 - 1;
    const end = far < 0 ? LOW : HIGH;
    MIDDLE.forEach((from, c) => {
      image.data[4 * i + c] = from + (end[c] - from) * Math.abs(far);
    });
    image.data[4 * i + 3] = 255;
  });
  context.putImageData(image, 0, 0);
}

function setUpTable(root) {
  const { frames, shares, densities } = DATA;
  const tables = frames.map((hex) => hex.match(/../g).map((byte) => parseInt(byte, 16)));
  const still = window.matchMedia("(prefers-reduced-motion: reduce)");
  const canvas = root.querySelector("[data-rebuilt]");
  let shown = tables[0];
  let frame = 0;
  paint(root.querySelector("[data-measured]"), tables.at(-1));
  follow(root.querySelector("[data-directions]"), (k) => {
    const from = shown;
    const start = performance.now();
    const step = (now) => {
      const t = still.matches ? 1 : Math.min(1, Math.max(0, now - start) / SHARPEN_MS);
      shown = tables[k].map((to, i) => from[i] + (to - from[i]) * t);
      paint(canvas, shown);
      if (t < 1) frame = requestAnimationFrame(step);
    };
    cancelAnimationFrame(frame);
    step(start);
    root.querySelector("[data-k]").textContent = plural(k, "direction", "directions");
    root.querySelector("[data-share]").textContent = `${Math.round(shares[k] * 100)}%`;
    for (const cell of root.querySelectorAll("[data-density]")) {
      const value = densities[cell.dataset.density][k];
      cell.textContent = value.toFixed(value < 2 ? 2 : 1);
    }
  });
}

setUpTable(document.querySelector("[data-table]"));
