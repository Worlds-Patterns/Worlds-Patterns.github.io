/* Homepage "journey" timeline: draws the river behind the cards and handles the track filter. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const WX = ["#22a06b", "#e5484d", "#d97706", "#71717a", "#3b82f6"];

  function wave(cx, H, amp, len, phase) {
    let d = "";
    for (let y = 0; y <= H; y += 8) {
      const x = cx + amp * Math.sin(y / len + phase) + amp * 0.45 * Math.sin(y / (len * 0.37) + phase * 2.1);
      d += (y ? "L" : "M") + x.toFixed(1) + " " + y;
    }
    return d;
  }

  function draw(el) {
    const node = el.querySelector(".wp-jr-item:not([hidden]) .wp-jr-node");
    if (!node) return;
    let svg = el.querySelector("svg.wp-jr-river");
    if (!svg) {
      svg = document.createElementNS(NS, "svg");
      svg.setAttribute("class", "wp-jr-river");
      svg.setAttribute("aria-hidden", "true");
      el.prepend(svg);
    }
    const box = el.getBoundingClientRect(), nb = node.getBoundingClientRect();
    const W = Math.round(box.width), H = Math.round(box.height);
    const cx = nb.left + nb.width / 2 - box.left;
    const wide = W > 700, amp = wide ? 13 : 3;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    svg.setAttribute("width", W);
    svg.setAttribute("height", H);
    let dots = "", seed = 7;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let y = 30, k = 0; y < H - 20; y += 46 + rnd() * 50, k++) {
      const side = rnd() < 0.5 ? -1 : 1, off = (wide ? 14 : 5) + rnd() * (wide ? 22 : 5);
      dots += `<circle cx="${(cx + side * off).toFixed(1)}" cy="${y.toFixed(1)}" r="${(1.4 + rnd() * 1.8).toFixed(1)}" fill="${WX[k % 5]}" opacity=".38"/>`;
    }
    svg.innerHTML =
      `<path class="b1" d="${wave(cx, H, amp, 150, 0.4)}" stroke-width="${wide ? 22 : 9}"/>` +
      `<path class="b2" d="${wave(cx, H, amp * 1.25, 210, 2.2)}" stroke-width="${wide ? 8 : 3.5}"/>` +
      `<path class="core" d="${wave(cx, H, amp * 0.22, 260, 1.1)}"/>` + dots;
  }

  function deal(el) {
    let k = 0;
    el.querySelectorAll(".wp-jr-item:not(.wide)").forEach((it) => {
      it.classList.remove("L", "R");
      if (!it.hidden) it.classList.add("RL"[k++ % 2]);
    });
  }

  function init(root) {
    root.querySelectorAll("[data-journey]").forEach((el) => {
      if (el.dataset.ready) return;
      el.dataset.ready = "1";
      draw(el);
      if (window.ResizeObserver) new ResizeObserver(() => draw(el)).observe(el);
      else window.addEventListener("resize", () => draw(el));
      const chips = el.parentElement.querySelector(".wp-jr-chips");
      if (!chips) return;
      chips.querySelectorAll("button").forEach((btn) => {
        btn.onclick = () => {
          chips.querySelectorAll("button").forEach((b) => b.classList.toggle("on", b === btn));
          const t = btn.dataset.track;
          el.querySelectorAll(".wp-jr-item").forEach((it) => {
            it.hidden = !!t && it.dataset.track !== t && it.dataset.track !== "root";
          });
          deal(el);
          draw(el);
        };
      });
    });
  }

  if (window.document$) document$.subscribe(({ body }) => init(body));
  else document.addEventListener("DOMContentLoaded", () => init(document.body));
})();
