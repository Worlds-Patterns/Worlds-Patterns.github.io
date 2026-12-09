/* 交互图解：阴阳爻位、八卦立方体、五行生克图；注释「引用本条」按钮。
   Interactive figures: yin–yang lines, trigram cube, five-phase graph; annotation cite button. */
(function () {
  const SVGNS = "http://www.w3.org/2000/svg";
  const el = (t, a = {}, p) => {
    const e = document.createElementNS(SVGNS, t);
    for (const k in a) e.setAttribute(k, a[k]);
    if (p) p.appendChild(e);
    return e;
  };
  const isEn = () => (document.documentElement.lang || "").startsWith("en");
  const css = (v) => getComputedStyle(document.body).getPropertyValue(v).trim();
  const C = () => ({
    fg: css("--md-default-fg-color") || "#18181b",
    faint: css("--wp-faint") || "#a1a1aa",
    line: css("--wp-line") || "#d4d4d8",
    accent: css("--md-accent-fg-color") || "#4f46e5",
    warm: css("--wp-warm") || "#b45309",
    bg: css("--md-default-bg-color") || "#fff",
  });

  function yao(bit, onclick, cls = "") {
    const s = document.createElement("span");
    s.className = "wp-yao " + (bit ? "y" : "n") + " " + cls;
    if (onclick) s.onclick = onclick;
    return s;
  }

  /* ---------- 阴阳：两仪 → 四象 → 八卦 ---------- */
  function bits(box) {
    box.innerHTML = "";
    const levels = [[1], [1, 0], [1, 0, 1]];
    const names = isEn() ? ["two modes", "four images", "eight trigrams"] : ["两仪", "四象", "八卦"];
    levels.forEach((b, li) => {
      const d = document.createElement("div");
      d.className = "wp-lvl";
      const stack = document.createElement("div");
      stack.className = "wp-stack";
      b.forEach((v, i) => {
        const y = yao(v, () => { b[i] ^= 1; y.className = "wp-yao " + (b[i] ? "y" : "n"); });
        stack.appendChild(y);
      });
      d.appendChild(stack);
      const n = document.createElement("span");
      n.className = "wp-n";
      n.textContent = "2" + ["¹", "²", "³"][li] + " = " + (1 << (li + 1));
      d.appendChild(n);
      d.appendChild(document.createTextNode(names[li]));
      box.appendChild(d);
    });
  }

  /* ---------- 八卦：立方体 ---------- */
  // lines bottom → top, 1 = yang
  const TRI = {
    "111": ["乾", "☰", "天", "Qian", "heaven"], "110": ["兑", "☱", "泽", "Dui", "lake"],
    "101": ["离", "☲", "火", "Li", "fire"], "100": ["震", "☳", "雷", "Zhen", "thunder"],
    "011": ["巽", "☴", "风", "Xun", "wind"], "010": ["坎", "☵", "水", "Kan", "water"],
    "001": ["艮", "☶", "山", "Gen", "mountain"], "000": ["坤", "☷", "地", "Kun", "earth"],
  };
  const key = (b) => b.join("");
  const proj = ([x, y, z]) => [80 + x * 170 + y * 80, 320 - y * 80 - z * 200];

  function cube(svg, ctrl, info) {
    let tri = [1, 0, 0];
    function draw() {
      const c = C();
      svg.innerHTML = "";
      const k = key(tri), anti = key(tri.map((b) => 1 - b));
      const vs = Object.keys(TRI);
      vs.forEach((a) => vs.forEach((b) => {
        if (a < b) {
          let d = 0;
          for (let i = 0; i < 3; i++) d += a[i] !== b[i];
          if (d === 1) {
            const [x1, y1] = proj(a.split("").map(Number)), [x2, y2] = proj(b.split("").map(Number));
            const hot = a === k || b === k;
            el("line", { x1, y1, x2, y2, stroke: hot ? c.accent : c.line, "stroke-width": hot ? 2 : 1.2 }, svg);
          }
        }
      }));
      const [ax, ay] = proj(tri), [bx, by] = proj(tri.map((b) => 1 - b));
      el("line", { x1: ax, y1: ay, x2: bx, y2: by, stroke: c.warm, "stroke-width": 1.2, "stroke-dasharray": "4 4" }, svg);
      vs.forEach((v) => {
        const [x, y] = proj(v.split("").map(Number));
        const on = v === k, op = v === anti;
        const col = on ? c.accent : op ? c.warm : c.faint;
        const g = el("g", { style: "cursor:pointer" }, svg);
        g.onclick = () => { tri = v.split("").map(Number); render(); };
        el("circle", { cx: x, cy: y, r: on ? 9 : 6, fill: on ? c.accent : op ? c.warm : c.bg, stroke: col, "stroke-width": 1.5 }, g);
        const t = el("text", { x: x + 12, y: y - 8, "font-size": 15, fill: on || op ? col : c.fg, "font-weight": on || op ? 700 : 400 }, g);
        t.textContent = TRI[v][1] + " " + (isEn() ? TRI[v][3] : TRI[v][0]);
        const s = el("text", { x: x + 12, y: y + 10, "font-size": 11, fill: c.faint, "font-family": "ui-monospace,Menlo,monospace" }, g);
        s.textContent = v;
      });
    }
    function panel() {
      if (!ctrl) return;
      ctrl.innerHTML = "";
      tri.forEach((b, i) => ctrl.appendChild(yao(b, () => { tri[i] ^= 1; render(); }, "wide")));
      const k = key(tri), t = TRI[k];
      const cuo = TRI[key(tri.map((b) => 1 - b))], zong = TRI[key([...tri].reverse())];
      const val = tri[0] * 4 + tri[1] * 2 + tri[2];
      const bin = val.toString(2).padStart(3, "0");
      info.innerHTML = isEn()
        ? `<div class="wp-big">${t[1]} ${t[3]} ${t[0]} · ${t[4]}</div>
           <div>lines <code>${k}</code> · Fu Xi order no. ${8 - val} (binary <code>${bin}</code> = ${val})</div>
           <div>complement 错: ${cuo[1]} ${cuo[3]} · reversal 综: ${zong[1]} ${zong[3]}</div>
           <div class="wp-hint">Click a line to toggle it (bottom to top), or click a vertex.</div>`
        : `<div class="wp-big">${t[1]} ${t[0]} · ${t[2]}</div>
           <div>爻位 <code>${k}</code> · 先天序第 ${8 - val}（二进制 <code>${bin}</code> = ${val}）</div>
           <div>错卦 ${cuo[1]} ${cuo[0]} · 综卦 ${zong[1]} ${zong[0]}</div>
           <div class="wp-hint">点爻线切换阴阳（自下而上：初、二、三爻），也可以直接点立方体的顶点。</div>`;
    }
    function render() { draw(); panel(); }
    render();
  }

  /* ---------- 五行 ---------- */
  function wuxing(svg) {
    const P = isEn() ? ["Wood", "Fire", "Earth", "Metal", "Water"] : ["木", "火", "土", "金", "水"];
    const COL = ["#15803d", "#dc2626", "#a16207", "#71717a", "#2563eb"];
    const REL = isEn()
      ? { 1: "I generate", 2: "I overcome", 3: "overcomes me", 4: "generates me" }
      : { 1: "我生", 2: "我克", 3: "克我", 4: "生我" };
    let sel = 0;
    const R = 140, cx = 200, cy = 195;
    const pos = (i) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / 5; return [cx + R * Math.cos(a), cy + R * Math.sin(a)]; };
    if (isEn()) svg.setAttribute("viewBox", "-80 0 560 380");
    function draw() {
      const c = C();
      svg.innerHTML = "";
      const defs = el("defs", {}, svg);
      [c.line, c.accent, c.warm].forEach((col, i) => {
        const m = el("marker", { id: "wxm" + i, viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" }, defs);
        el("path", { d: "M0,0L10,5L0,10z", fill: col }, m);
      });
      for (let i = 0; i < 5; i++) for (const k of [1, 2]) {
        const j = (i + k) % 5;
        const [x1, y1] = pos(i), [x2, y2] = pos(j);
        const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy), u = [dx / L, dy / L], r = 30;
        const hot = i === sel || j === sel;
        const m = hot ? (k === 1 ? 1 : 2) : 0;
        el("line", {
          x1: x1 + u[0] * r, y1: y1 + u[1] * r, x2: x2 - u[0] * r, y2: y2 - u[1] * r,
          stroke: [c.line, c.accent, c.warm][m], "stroke-width": hot ? 2 : 1.2,
          "stroke-dasharray": k === 2 ? "5 4" : "", "marker-end": `url(#wxm${m})`,
        }, svg);
      }
      for (let i = 0; i < 5; i++) {
        const [x, y] = pos(i), on = i === sel;
        const g = el("g", { style: "cursor:pointer" }, svg);
        g.onclick = () => { sel = i; draw(); };
        el("circle", { cx: x, cy: y, r: 26, fill: on ? COL[i] : c.bg, stroke: COL[i], "stroke-width": 2 }, g);
        const t = el("text", { x, y: y + (isEn() ? 4 : 7), "text-anchor": "middle", "font-size": isEn() ? 12 : 20, "font-weight": 700, fill: on ? "#fff" : COL[i] }, g);
        t.textContent = P[i];
        const n = el("text", { x, y: y + 44, "text-anchor": "middle", "font-size": 11, fill: c.faint, "font-family": "ui-monospace,Menlo,monospace" }, g);
        n.textContent = i;
        if (!on) {
          const d = (i - sel + 5) % 5;
          const lab = el("text", { x: x + (x < cx ? -34 : 34), y: y - 22, "text-anchor": x < cx ? "end" : "start", "font-size": 12.5, fill: c.fg }, svg);
          lab.textContent = REL[d];
        }
      }
    }
    draw();
  }

  function init(root) {
    root.querySelectorAll("[data-fig=bits]").forEach(bits);
    root.querySelectorAll("[data-fig=cube]").forEach((svg) => {
      const box = svg.closest("[data-fig-group]") || root;
      cube(svg, box.querySelector("[data-fig=tri-lines]"), box.querySelector("[data-fig=tri-info]"));
    });
    root.querySelectorAll("[data-fig=wuxing]").forEach(wuxing);
    root.querySelectorAll(".anno-cite").forEach((a) => {
      a.onclick = (e) => {
        e.preventDefault();
        navigator.clipboard && navigator.clipboard.writeText(a.dataset.cite);
        const old = a.textContent;
        a.textContent = a.dataset.done;
        setTimeout(() => (a.textContent = old), 1600);
      };
    });
  }

  if (window.document$) document$.subscribe(({ body }) => init(body));
  else document.addEventListener("DOMContentLoaded", () => init(document.body));
})();
