/* Homepage "journey" timeline.
   1. layout(): on wide screens, slides each card up beside the previous one on the other bank, so the two
      banks interlock instead of leaving half of every row empty. Without this script the cards simply stack.
   2. draw(): a river that starts as two streams under the "two sources" card, joins at the first stop and
      winds through every stop; small five-phase dots drift downstream.
   3. the track filter (only rendered when there is more than one track). */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const WX = ["#22a06b", "#e5484d", "#d97706", "#71717a", "#3b82f6"];
  const wideMq = window.matchMedia("(min-width: 761px)");
  const still = window.matchMedia("(prefers-reduced-motion: reduce)");
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  let uid = 0;

  function layout(el) {
    const items = [...el.querySelectorAll(".wp-jr-item:not([hidden])")];
    const end = el.querySelector(".wp-jr-end");
    el.querySelectorAll(".wp-jr-item").forEach((it) => { it.style.marginTop = ""; });
    if (end) end.style.marginTop = "";
    if (!wideMq.matches) return;
    const GAP = 26, top0 = () => el.getBoundingClientRect().top;
    const bottom = { L: 0, R: 0 };
    let prevTop = null, prevH = 0, last = null;
    for (const it of items) {
      const r = it.getBoundingClientRect();
      const y = r.top - top0(), h = r.height;
      if (it.classList.contains("wide")) {
        bottom.L = bottom.R = y + h + 50;        // room for the two streams to meet
        prevTop = null; last = y + h;
        continue;
      }
      const side = it.classList.contains("L") ? "L" : "R";
      let want = bottom[side] + GAP;
      if (prevTop !== null) want = Math.max(want, prevTop + clamp(prevH * 0.42, 100, 210));
      if (Math.abs(want - y) > 0.5) it.style.marginTop = (want - y) + "px";
      bottom[side] = want + h; prevTop = want; prevH = h; last = want + h;
    }
    // the last card in the list may end above a taller card on the other bank
    if (end && last !== null) end.style.marginTop = Math.max(0, Math.max(bottom.L, bottom.R) - last - 24) + "px";
  }

  /* smooth vertical-tangent curve through the stops; `sway` bows the segment when the stops share an x */
  function through(pts, sway) {
    let d = `M${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
    for (let i = 1; i < pts.length; i++) {
      const [x0, y0] = pts[i - 1], [x1, y1] = pts[i], dy = y1 - y0;
      const s = Math.abs(x1 - x0) < 6 ? sway * (i % 2 ? 1 : -1) : 0;
      d += ` C${(x0 + s).toFixed(1)} ${(y0 + dy * 0.5).toFixed(1)} ${(x1 + s).toFixed(1)} ${(y1 - dy * 0.5).toFixed(1)} ${x1.toFixed(1)} ${y1.toFixed(1)}`;
    }
    return d;
  }

  function draw(el) {
    let svg = el.querySelector("svg.wp-jr-river");
    if (!svg) {
      svg = document.createElementNS(NS, "svg");
      svg.setAttribute("class", "wp-jr-river");
      svg.setAttribute("aria-hidden", "true");
      svg.dataset.id = "jr" + (++uid);
      el.prepend(svg);
    }
    const id = svg.dataset.id, box = el.getBoundingClientRect();
    const W = Math.round(box.width), H = Math.round(box.height), wide = wideMq.matches;
    const mid = (n) => { const b = n.getBoundingClientRect(); return [b.left + b.width / 2 - box.left, b.top + b.height / 2 - box.top]; };
    const items = [...el.querySelectorAll(".wp-jr-item:not([hidden])")];
    const stops = items.filter((it) => !wide || !it.classList.contains("wide")).map((it) => mid(it.querySelector(".wp-jr-node i")));
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    svg.setAttribute("width", W);
    svg.setAttribute("height", H);
    if (!stops.length) { svg.innerHTML = ""; return; }

    // Two streams leave the bottom edge of the "two sources" card. Stops marked data-stream belong to the left
    // source only: the left stream runs through them and the right one joins at the first unmarked stop.
    // With no marked stop, the two meet in the middle above the first stop.
    let streams = "", head = [], from = 0;
    const src = wide && items[0] && items[0].classList.contains("wide") ? items[0].querySelector(".wp-jr-card") : null;
    const stopItems = items.filter((it) => !wide || !it.classList.contains("wide"));
    if (src) {
      const c = src.getBoundingClientRect(), y0 = c.bottom - box.top, cx = c.left - box.left + c.width / 2;
      const xl = c.left - box.left + c.width * 0.25, xr = c.left - box.left + c.width * 0.75;
      let pre = 0;
      while (pre < stopItems.length - 1 && stopItems[pre].dataset.stream) pre++;
      const f = (v) => v.toFixed(1);
      if (pre) {
        const [ax, ay] = stops[0], [mx, my] = stops[pre];
        streams = `M${f(xl)} ${f(y0)} C${f(xl)} ${f(y0 + 64)} ${f(ax)} ${f(y0 - 6)} ${f(ax)} ${f(ay)}` +
          through(stops.slice(0, pre + 1), 26).replace(/^M[^C]+/, "") +
          ` M${f(xr)} ${f(y0)} C${f(xr)} ${f(y0 + (my - y0) * 0.55)} ${f(mx)} ${f(y0 + (my - y0) * 0.35)} ${f(mx)} ${f(my)}`;
        from = pre;
      } else {
        const yc = y0 + Math.min(52, (stops[0][1] - y0) * 0.6);
        [xl, xr].forEach((x0) => {
          streams += `M${f(x0)} ${f(y0)} C${f(x0)} ${f(y0 + (yc - y0) * 0.9)} ${f(cx + (x0 - cx) * 0.45)} ${f(yc - 4)} ${f(cx)} ${f(yc)}`;
        });
        head = [[cx, yc]];
      }
    }
    const end = el.querySelector(".wp-jr-end");
    const lastX = stops[stops.length - 1][0];
    const tail = end ? [wide ? mid(end)[0] : lastX, end.getBoundingClientRect().bottom - box.top - 4] : [lastX, H - 8];
    const main = through([...head, ...stops.slice(from), tail], wide ? 26 : 7);

    const bedW = wide ? 20 : 9, waterW = wide ? 7 : 3.5;
    let dots = "";
    const n = clamp(Math.round(H / 230), 3, 9), dur = clamp(H / 42, 12, 60);
    for (let k = 0; k < n && !still.matches; k++) {
      dots += `<circle r="${wide ? 3.2 : 2.4}" fill="${WX[k % 5]}" opacity=".9"><animateMotion dur="${dur.toFixed(1)}s" begin="-${((k * dur) / n).toFixed(2)}s" repeatCount="indefinite"><mpath href="#${id}-p"/></animateMotion></circle>`;
    }
    svg.innerHTML =
      `<defs><linearGradient id="${id}-g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="${H}">` +
      `<stop offset="0" stop-color="#0f2a4a"/><stop offset=".18" stop-color="#315efb"/><stop offset=".7" stop-color="#3b82f6"/>` +
      `<stop offset=".93" stop-color="#22a06b"/><stop offset="1" stop-color="#22a06b" stop-opacity="0"/></linearGradient></defs>` +
      (streams ? `<path class="bed" d="${streams}" stroke-width="${bedW * 0.6}"/><path class="water" d="${streams}" stroke="url(#${id}-g)" stroke-width="${waterW * 0.6}"/><path class="current" d="${streams}" stroke-width="1.4"/>` : "") +
      `<path class="bed" d="${main}" stroke-width="${bedW}"/>` +
      `<path class="water" id="${id}-p" d="${main}" stroke="url(#${id}-g)" stroke-width="${waterW}"/>` +
      `<path class="current" d="${main}" stroke-width="${wide ? 2 : 1.2}"/>` + dots;
  }

  function deal(el) {
    let k = 0;
    el.querySelectorAll(".wp-jr-item:not(.wide)").forEach((it) => {
      it.classList.remove("L", "R");
      if (!it.hidden) it.classList.add("LR"[k++ % 2]);
    });
  }

  /* 书影：点开在本页放大，说明和来源链接放在图下 */
  function zoom(btn) {
    const en = document.documentElement.lang.startsWith("en");
    const im = btn.querySelector("img");
    const box = document.createElement("div");
    box.className = "wp-zoom";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-modal", "true");
    const fig = document.createElement("figure");
    const big = document.createElement("img");
    big.src = im.currentSrc || im.src; big.alt = im.alt;
    const cap = document.createElement("figcaption");
    cap.textContent = btn.dataset.note + (btn.dataset.lic ? (en ? " (" + btn.dataset.lic + ")" : "（" + btn.dataset.lic + "）") : "");
    if (btn.dataset.src) {
      const a = document.createElement("a");
      a.href = btn.dataset.src; a.target = "_blank"; a.rel = "noopener";
      a.textContent = en ? "Source ↗" : "来源 ↗";
      cap.append(" ", a);
    }
    const x = document.createElement("button");
    x.type = "button"; x.className = "wp-zoom-x"; x.textContent = "×";
    x.setAttribute("aria-label", en ? "Close" : "关闭");
    fig.append(big, cap); box.append(fig, x);
    const close = () => { box.remove(); document.removeEventListener("keydown", key); btn.focus(); };
    const key = (e) => { if (e.key === "Escape") close(); };
    box.addEventListener("click", (e) => { if (!e.target.closest("a")) close(); });
    document.addEventListener("keydown", key);
    document.body.appendChild(box);
    x.focus();
  }

  function init(root) {
    root.querySelectorAll("[data-zoom]").forEach((b) => { if (!b.dataset.z) { b.dataset.z = "1"; b.addEventListener("click", () => zoom(b)); } });
    root.querySelectorAll("[data-journey]").forEach((el) => {
      if (el.dataset.ready) return;
      el.dataset.ready = "1";
      let queued = false;
      const refresh = () => { layout(el); draw(el); };
      const later = () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; refresh(); }); } };
      refresh();
      if (window.ResizeObserver) new ResizeObserver(later).observe(el);
      else window.addEventListener("resize", later);
      el.querySelectorAll("img").forEach((im) => { if (!im.complete) im.addEventListener("load", later); });
      el.querySelectorAll("details").forEach((d) => d.addEventListener("toggle", refresh));
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(later);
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
          refresh();
        };
      });
    });
  }

  if (window.document$) document$.subscribe(({ body }) => init(body));
  else document.addEventListener("DOMContentLoaded", () => init(document.body));
})();
