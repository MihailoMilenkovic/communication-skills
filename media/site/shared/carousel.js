// Two rows that a visitor moves sideways: cards, and large pictures that fill the window. Both go
// round without an end. A trackpad, a finger and a mouse move them, and there are two arrows. Without
// this script the cards scroll and the pictures stand one below the other.

"use strict";

const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
// A finger or a mouse that moves less than this presses, and more than this drags.
const DRAG_PX = 6;
// A swipe on a trackpad has ended when nothing came for this time.
const QUIET_MS = 110;
// How far a swipe on a trackpad goes before a row of large pictures moves on to the next one.
const SWIPE_PX = 60;
// How fast the row settles: after half a second it stands.
const PULL_PER_MS = 0.013;

/**
 * Let `row` go round. `visible` is how many of its parts show, as a function. With `single`, one swipe
 * moves it by one part. `turned` runs when it sets off to another part, and `stopped` when it stands.
 *
 * Only this script moves the row: it doesn't scroll. `at` is the part that stands at the left edge,
 * with a fraction while it moves, and it counts on without an end. Each part is drawn at its shortest
 * way from there, so no part has to change its place in the page. `goal` is always a whole part, so
 * whatever happens on the way, the row ends in line.
 */
function goRound(row, { visible, single = false, turned = () => {}, stopped = () => {} }) {
  const parts = [...row.children];
  const count = parts.length;
  const drawn = new Array(count);
  let step = 1;
  let lead = 0;
  let at = 0;
  let goal = 0;
  let speed = 0;
  let frame = 0;
  let before = 0;

  const wrap = (number) => ((number % count) + count) % count;

  function draw() {
    for (let i = 0; i < count; i++) {
      const place = (wrap(i - at + lead) - lead - i) * step;
      if (place === drawn[i]) continue;
      drawn[i] = place;
      parts[i].style.translate = place === 0 ? "none" : `${place}px`;
    }
    row.dispatchEvent(new Event("turn"));
  }

  /** Measure once for each size of the window; a move reads nothing from the page. */
  function measure() {
    step = parts[0].getBoundingClientRect().width + (parseFloat(getComputedStyle(row).columnGap) || 0);
    lead = Math.floor((count - visible(step)) / 2);
    draw();
  }

  function stand() {
    cancelAnimationFrame(frame);
    [frame, speed, at] = [0, 0, goal];
    draw();
    stopped();
  }

  /** One frame of a spring that never swings past its goal. It keeps its speed when the goal changes. */
  function glide(now) {
    const time = Math.min(64, now - before);
    before = now;
    const far = at - goal;
    const pull = speed + PULL_PER_MS * far;
    const fades = Math.exp(-PULL_PER_MS * time);
    at = goal + (far + pull * time) * fades;
    speed = (speed - PULL_PER_MS * pull * time) * fades;
    if (Math.abs(at - goal) * step < 0.3 && Math.abs(speed) * step < 0.02) {
      stand();
      return;
    }
    draw();
    frame = requestAnimationFrame(glide);
  }

  /** Go to a whole part, from wherever the row is. */
  function go(to, instantly = calm.matches) {
    const other = to !== goal;
    goal = to;
    if (other) turned(wrap(goal), instantly);
    if (instantly) stand();
    else if (!frame) {
      before = performance.now();
      frame = requestAnimationFrame(glide);
    }
  }

  const move = (by) => go(goal + by);

  /** Go to the part with this number, the shorter way round. */
  function open(index, instantly) {
    const right = wrap(index - goal);
    go(goal + (right > count / 2 ? right - count : right), instantly);
  }

  /** Hold the row where it is, to move it by hand. */
  function hold() {
    cancelAnimationFrame(frame);
    [frame, speed] = [0, 0];
  }

  function put(place) {
    at = place;
    draw();
  }

  const round = { at: () => at, goal: () => goal, step: () => step, single, move, go, hold, put };
  dragByHand(row, round, (now) => { speed = now; });
  swipe(row, round);
  row.addEventListener("keydown", (event) => {
    const by = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (!by || event.target !== row) return;
    event.preventDefault();
    move(by);
  });
  // The keys can reach a part that doesn't show.
  row.addEventListener("focusin", (event) => {
    const index = parts.findIndex((part) => part.contains(event.target));
    if (index >= 0 && event.target.matches(":focus-visible") && wrap(index - goal) >= visible(step)) open(index);
  });
  row.classList.add("runs");
  measure();
  new ResizeObserver(measure).observe(row);
  return { move, open };
}

/** The whole part to end at, after a drag from `from` to `to` in parts, with the speed at the end. */
function lands(from, to, speed, single) {
  // A flick carries it further, and a fifth of the way is enough to go on to the next one.
  const far = to - from + speed * 150;
  const parts = Math.sign(far) * Math.ceil(Math.max(0, Math.abs(far) - 0.2));
  return from + (single ? Math.max(-1, Math.min(1, parts)) : parts);
}

/** Drag `row` with a finger or a mouse. The browser keeps the way up and down (touch-action). */
function dragByHand(row, round, push) {
  const sliders = "input, select, video, [data-slider]";
  // With a mouse, words can still be selected.
  const words = "button, a, summary, p, h2, h3, .inside";
  let from = null;

  row.addEventListener("dragstart", (event) => event.preventDefault());
  row.addEventListener("pointerdown", (event) => {
    const mouse = event.pointerType === "mouse";
    if (from || event.button !== 0 || event.target.closest(sliders) || (mouse && event.target.closest(words))) return;
    from = { x: event.clientX, id: event.pointerId, goal: round.goal(), drags: false, speed: 0, time: event.timeStamp, last: event.clientX };
  });
  row.addEventListener("pointermove", (event) => {
    if (event.pointerId !== from?.id) return;
    if (!from.drags) {
      if (Math.abs(event.clientX - from.x) < DRAG_PX) return;
      from.drags = true;
      row.setPointerCapture(from.id);
      row.classList.add("dragged");
      round.hold();
      [from.x, from.at] = [event.clientX, round.at()];
    }
    const time = Math.max(1, event.timeStamp - from.time);
    from.speed = 0.6 * ((from.last - event.clientX) / round.step() / time) + 0.4 * from.speed;
    [from.time, from.last] = [event.timeStamp, event.clientX];
    round.put(from.at + (from.x - event.clientX) / round.step());
  });
  const release = (event) => {
    if (event.pointerId !== from?.id) return;
    if (from.drags) {
      row.classList.remove("dragged");
      // A hand that has stopped before it lets go doesn't flick.
      const speed = event.timeStamp - from.time < 80 ? from.speed : 0;
      push(speed);
      round.go(lands(from.goal, round.at(), speed, round.single));
      // The end of a drag is not a press on what lies under it.
      const nothing = (click) => { click.preventDefault(); click.stopPropagation(); };
      row.addEventListener("click", nothing, { capture: true, once: true });
      setTimeout(() => row.removeEventListener("click", nothing, { capture: true }), 0);
    }
    from = null;
  };
  row.addEventListener("pointerup", release);
  row.addEventListener("pointercancel", release);
}

/**
 * Follow a trackpad. After the fingers are gone it still sends smaller and smaller steps for a second.
 * A row of large pictures goes on by one at the first clear move, and leaves out the rest of the swipe.
 */
function swipe(row, round) {
  let timer = 0;
  let from = null;
  let done = false;
  let usual = 0;
  let sum = 0;
  let last = { time: 0, far: 0 };

  function end() {
    if (from !== null) round.go(lands(from, round.at(), 0, round.single));
    [from, sum] = [null, 0];
  }

  row.addEventListener("wheel", (event) => {
    const far = event.deltaMode === 1 ? event.deltaX * 16 : event.deltaX;
    if (event.ctrlKey || Math.abs(far) <= Math.abs(event.deltaY)) return;
    event.preventDefault();
    clearTimeout(timer);
    timer = setTimeout(end, QUIET_MS);
    if (done) {
      // The rest of a swipe only gets weaker, also when the page was busy and a part of it comes late.
      // So a new swipe is a much stronger step, one as strong after a pause, or any after a long one.
      const pause = event.timeStamp - last.time;
      const stronger = Math.abs(far) > 3 && Math.abs(far) >= last.far && pause > QUIET_MS;
      const again = stronger || pause > 5 * QUIET_MS || (Math.abs(far) > 12 && Math.abs(far) > 2.5 * usual);
      usual = 0.7 * usual + 0.3 * Math.abs(far);
      last = { time: event.timeStamp, far: Math.abs(far) };
      if (!again) return;
      [done, sum] = [false, 0];
    }
    if (from === null) {
      from = round.goal();
      round.hold();
    }
    sum += far;
    if (round.single && Math.abs(sum) >= SWIPE_PX) {
      round.go(from + Math.sign(sum));
      [from, done, usual] = [null, true, Math.abs(far)];
      last = { time: event.timeStamp, far: Math.abs(far) };
      return;
    }
    round.put(round.at() + far / round.step());
  }, { passive: false });
}

/** A row of cards: an arrow moves it by as many as fit. */
function strip(row) {
  const sides = row.closest("section").querySelector("[data-sides]");
  const [back, on] = sides.querySelectorAll("button");
  const cards = [...row.children];
  let fit = 1;
  // The row runs to the edges of the window, and the cards stand between its paddings.
  const visible = (step) => {
    const room = row.clientWidth - 2 * parseFloat(getComputedStyle(row).paddingLeft);
    fit = Math.max(1, Math.round(room / step));
    return fit;
  };
  const round = goRound(row, { visible });

  /** An address may name a card. */
  function openLinked() {
    const target = document.getElementById(location.hash.slice(1));
    const index = cards.findIndex((card) => card.contains(target));
    if (target && index >= 0) round.open(index, true);
  }

  back.addEventListener("click", () => round.move(-fit));
  on.addEventListener("click", () => round.move(fit));
  sides.hidden = false;
  window.addEventListener("hashchange", openLinked);
  openLinked();
}

/** Large pictures side by side: each fills the window. */
function slides(stage) {
  const reel = stage.querySelector("[data-reel]");
  const all = [...reel.children];
  const bar = stage.querySelector("[data-slides-bar]");
  const names = [...bar.querySelectorAll("a")];
  const sides = stage.querySelector("[data-sides]");
  const [back, on] = sides.querySelectorAll("button");
  let now = -1;
  // The one that the address stands for. It only changes when the visitor goes to another one.
  let told = 0;

  // The row is as high as the picture that shows, also when its maths opens.
  const fit = () => { reel.style.height = `${all[now].offsetHeight}px`; };
  const sizes = new ResizeObserver(fit);

  /** Show one of them. Its height glides in only while the row moves to it. */
  function show(index, instantly = true) {
    reel.classList.toggle("glides", !instantly);
    now = index;
    all.forEach((slide, i) => { slide.inert = i !== now; });
    names.forEach((name, i) => {
      if (i === now) name.setAttribute("aria-current", "true");
      else name.removeAttribute("aria-current");
    });
    // On a phone the names scroll too, and the one that shows is in their middle.
    const list = names[now].closest("ul");
    const name = names[now].parentElement;
    list.scrollTo({ left: name.offsetLeft - (list.clientWidth - name.offsetWidth) / 2 });
    sides.classList.toggle("light", all[now].classList.contains("night"));
    sizes.disconnect();
    sizes.observe(all[now]);
    fit();
  }

  const toStart = () => stage.scrollIntoView({ block: "start", behavior: "instant" });

  function stopped() {
    reel.classList.remove("glides");
    if (now === told) return;
    told = now;
    // The address names the one that shows, so that it can be sent to somebody.
    history.replaceState(null, "", names[now].hash);
    // The page stays where it is, unless a short picture after a long one has ended above the window.
    if (reel.getBoundingClientRect().bottom < window.innerHeight / 3) toStart();
  }

  const round = goRound(reel, { visible: () => 1, single: true, turned: show, stopped });

  names.forEach((name, i) => name.addEventListener("click", (event) => {
    event.preventDefault();
    round.open(i);
  }));
  back.addEventListener("click", () => round.move(-1));
  on.addEventListener("click", () => round.move(1));

  /** An address may name one of them, or a place inside one, such as the number of a reference. */
  function openLinked() {
    const target = document.getElementById(location.hash.slice(1));
    const slide = target?.closest("[data-slide]");
    if (!slide || !reel.contains(slide)) return;
    told = all.indexOf(slide);
    round.open(told, true);
    if (target === slide) toStart();
    else target.scrollIntoView({ block: "center", inline: "nearest", behavior: "instant" });
  }

  show(0);
  bar.hidden = false;
  sides.hidden = false;
  window.addEventListener("hashchange", openLinked);
  // What opens a part of the maths measures the row again (fold.js).
  window.addEventListener("resize", fit);
  openLinked();
}

document.querySelectorAll("[data-strip]").forEach(strip);
document.querySelectorAll("[data-slides]").forEach(slides);
