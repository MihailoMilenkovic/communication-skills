// The email that gets shorter.
//
// It loses whole sentences. Each one is a row of its own: it fades, folds flat, and the
// rows below move up. The pale rows keep their type size and the yellow ones have fixed line
// breaks, so no word ever moves to another line. The yellow type takes the room that comes free.
// The build gives each sentence its turn (ecmedia.site_email).

"use strict";

const SMALLEST_PX = 16;
const MEASURED_PX = 100;
// How fast the text follows the handle: it covers 63% of the way in this time.
const FOLLOW_MS = 70;

const clamp = (x) => Math.min(1, Math.max(0, x));

/** Set up the email in `root`; return its stops, and how to put the cut at a place between them. */
function makeEmail(root) {
  const [sheet, status] = ["sheet", "status"].map((name) => root.querySelector(`[data-${name}]`));
  const still = window.matchMedia("(prefers-reduced-motion: reduce)");
  const rows = [...root.querySelectorAll("[data-turn]")].map((node) => ({
    node,
    inner: node.firstElementChild,
    turn: Number(node.dataset.turn),
    words: Number(node.dataset.words),
    ask: node.dataset.ask,
  }));
  const pale = rows.filter((r) => !r.ask);
  const yellow = rows.filter((r) => r.ask);
  // The stops, one for each number of sentences gone. A sentence goes over one unit, and there is
  // one idle unit where only the yellow is left. At the last one the whole email is gone.
  const stops = [...rows, null].map((_, i) => (i < pale.length ? i : i === pale.length ? i + 0.5 : i + 1));
  const starts = (row) => row.turn + (row.ask ? 1 : 0);
  let room = 0;
  let shown = 0;
  let target = 0;
  let before = 0;
  let frame = 0;

  /** Measure the rows once for each width; after that, a move of the handle is arithmetic. */
  function measure() {
    sheet.classList.add("live");
    const width = sheet.clientWidth;
    for (const r of pale) r.height = r.inner.offsetHeight;
    for (const r of yellow) {
      r.node.style.fontSize = `${MEASURED_PX}px`;
      r.height = r.inner.offsetHeight / MEASURED_PX;
      const widest = Math.max(...[...r.inner.children].map((line) => line.offsetWidth));
      r.most = (MEASURED_PX * width) / widest;
    }
    const least = sum(pale, (r) => r.height) + SMALLEST_PX * sum(yellow, (r) => r.height);
    room = Math.max(parseFloat(getComputedStyle(sheet).minHeight), least);
    sheet.style.height = `${room}px`;
    draw(shown);
  }

  const sum = (list, value) => list.reduce((total, r) => total + value(r), 0);

  /** Return the yellow type size that fills what the pale rows leave of the sheet. */
  function yellowSize() {
    const free = room - sum(pale, (r) => r.height * r.fold);
    let low = 0;
    let high = Math.max(...yellow.map((r) => r.most));
    for (let i = 0; i < 24; i++) {
      const size = (low + high) / 2;
      if (sum(yellow, (r) => r.height * Math.min(size, r.most) * r.fold) <= free) low = size;
      else high = size;
    }
    return low;
  }

  function draw(at) {
    for (const r of rows) {
      const gone = clamp(at - starts(r));
      // It is almost clear by the time that the rows around it close in.
      r.fold = 1 - clamp((gone - 0.2) / 0.8);
      r.inner.style.opacity = 1 - clamp(gone / 0.5);
      r.inner.style.transform = r.fold < 1 ? `scaleY(${r.fold})` : "";
      r.node.style.visibility = gone >= 0.5 ? "hidden" : "";
    }
    const size = yellowSize();
    const own = (r) => Math.min(size, r.most);
    for (const r of pale) r.node.style.height = `${r.height * r.fold}px`;
    // On a narrow screen the yellow type stops at the edge, and what is left goes between the rows.
    const taken = sum(pale, (r) => r.height * r.fold) + sum(yellow, (r) => r.height * own(r) * r.fold);
    const gap = Math.max(0, room - taken) / yellow.length;
    for (const r of yellow) {
      r.node.style.fontSize = `${own(r)}px`;
      r.node.style.height = `${(r.height * own(r) + gap) * r.fold}px`;
      r.node.style.paddingTop = `${(gap / 2) * r.fold}px`;
    }
  }

  /** Say how much is left, and which question comes back. */
  function say(at) {
    const left = rows.filter((r) => at - starts(r) < 0.5);
    const cut = rows.length - left.length;
    const phase = cut === 0 ? "whole" : cut < pale.length ? "cutting" : cut === pale.length ? "enough" : "short";
    if (root.dataset.phase !== phase) root.dataset.phase = phase;
    for (const question of root.querySelectorAll("[data-need]")) {
      question.classList.toggle("lost", !left.some((r) => r.ask === question.dataset.need));
    }
    const says = {
      whole: "",
      cutting: ". Keep going.",
      enough: ". That's all they need.",
      short: ". Now they have to ask.",
    }[phase];
    const words = `${sum(left, (r) => r.words)} words`;
    status.replaceChildren(Object.assign(document.createElement("b"), { textContent: words }), says);
  }

  function follow(now) {
    shown += (target - shown) * (1 - Math.exp(-Math.max(0, now - before) / FOLLOW_MS));
    before = now;
    if (Math.abs(target - shown) < 0.004) shown = target;
    draw(shown);
    frame = shown === target ? 0 : requestAnimationFrame(follow);
  }

  /** Move towards `at`, and say in words what is there. */
  function cut(at) {
    target = at;
    say(at);
    if (still.matches) {
      // Without motion a sentence is there or not, and nothing in between.
      shown = stops[rows.filter((r) => at - starts(r) >= 0.5).length];
      draw(shown);
    } else if (!frame) {
      before = performance.now();
      frame = requestAnimationFrame(follow);
    }
    return status.textContent;
  }

  new ResizeObserver(measure).observe(sheet.parentElement);
  document.fonts.ready.then(measure);
  say(0);
  return { stops, cut };
}

/** Give a slider the stops of the email for its keys. */
function moveByKeys(slider, stops) {
  slider.addEventListener("keydown", (event) => {
    const step = { ArrowRight: 1, ArrowUp: 1, PageUp: 1, ArrowLeft: -1, ArrowDown: -1, PageDown: -1 }[event.key];
    if (!step) return;
    event.preventDefault();
    const at = Number(slider.value);
    const next = step > 0 ? stops.find((s) => s > at) : stops.findLast((s) => s < at);
    if (next === undefined) return;
    slider.value = String(next);
    slider.dispatchEvent(new Event("input"));
  });
}

function setUpOpening(root) {
  const email = makeEmail(root);
  const slider = root.querySelector("[data-cutter]");
  slider.addEventListener("input", () => {
    slider.setAttribute("aria-valuetext", email.cut(Number(slider.value)));
  });
  moveByKeys(slider, email.stops);
}

setUpOpening(document.querySelector("#email"));
