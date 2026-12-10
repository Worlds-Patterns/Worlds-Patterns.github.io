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
    muted: css("--md-default-fg-color--light") || "#64748b",
  });

  function yao(bit, onclick, cls = "") {
    const s = document.createElement("span");
    s.className = "wp-yao " + (bit ? "y" : "n") + " " + cls;
    if (onclick) s.onclick = onclick;
    return s;
  }

  /* ---------- 阴阳：两仪 → 四象 → 八卦 ----------
     每一层各自独立：点一爻，只换那一爻的阴阳；下面随即写出现在是哪一个（名字与二进制，自下而上读）。 */
  const XIANG = { "11": ["太阳", "Greater Yang"], "10": ["少阴", "Lesser Yin"], "01": ["少阳", "Lesser Yang"], "00": ["太阴", "Greater Yin"] };
  function bitsName(b) {
    const k = b.join("");
    if (b.length === 1) return isEn() ? (b[0] ? "yang" : "yin") : (b[0] ? "阳" : "阴");
    if (b.length === 2) return XIANG[k][isEn() ? 1 : 0];
    const t = TRI[k];
    return t[1] + " " + (isEn() ? t[3] : t[0]);
  }
  function bits(box) {
    box.innerHTML = "";
    const levels = [[1], [1, 0], [1, 0, 1]];
    const names = isEn() ? ["2 polarities", "4 bigrams", "8 trigrams"] : ["两仪", "四象", "八卦"];
    levels.forEach((b, li) => {
      const d = document.createElement("div");
      d.className = "wp-lvl";
      const stack = document.createElement("div");
      stack.className = "wp-stack";
      const now = document.createElement("span");
      now.className = "wp-now";
      const show = (flash) => {
        now.replaceChildren(document.createTextNode(bitsName(b) + " "), Object.assign(document.createElement("code"), { textContent: b.join("") }));
        if (flash) { now.classList.remove("flash"); void now.offsetWidth; now.classList.add("flash"); }
      };
      b.forEach((v, i) => {
        const y = yao(v, () => { b[i] ^= 1; y.className = "wp-yao " + (b[i] ? "y" : "n"); y.setAttribute("aria-pressed", b[i] ? "true" : "false"); show(true); });
        y.setAttribute("role", "button"); y.tabIndex = 0; y.setAttribute("aria-pressed", v ? "true" : "false");
        y.setAttribute("aria-label", isEn() ? `line ${i + 1} from the bottom: toggle yin/yang` : `自下第 ${i + 1} 爻：切换阴阳`);
        y.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); y.click(); } });
        stack.appendChild(y);
      });
      d.appendChild(stack);
      show(false);
      d.appendChild(now);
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
  const IMG_EMOJI = { 天: "🌤️", 泽: "💦", 火: "🔥", 雷: "⚡", 风: "🌬️", 水: "💧", 山: "⛰️", 地: "🌍" };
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
        ? `<div class="wp-big">${t[1]} ${t[3]} ${t[0]} · ${IMG_EMOJI[t[2]]} ${t[4]}</div>
           <div>lines <code>${k}</code> · Fu Xi order no. ${8 - val} (binary <code>${bin}</code> = ${val})</div>
           <div>complement 错: ${cuo[1]} ${cuo[3]} · reversal 综: ${zong[1]} ${zong[3]}</div>
           <div class="wp-hint">Click a line to toggle it (bottom to top), or click a vertex.</div>`
        : `<div class="wp-big">${t[1]} ${t[0]} · ${IMG_EMOJI[t[2]]} ${t[2]}</div>
           <div>爻位 <code>${k}</code> · 先天序第 ${8 - val}（二进制 <code>${bin}</code> = ${val}）</div>
           <div>错卦 ${cuo[1]} ${cuo[0]} · 综卦 ${zong[1]} ${zong[0]}</div>
           <div class="wp-hint">点爻线切换阴阳（自下而上：初、二、三爻），也可以直接点立方体的顶点。</div>`;
    }
    function render() { draw(); panel(); }
    render();
  }

  /* ---------- 五行 ---------- */
  const WX_EMOJI = ["🌿", "🔥", "⛰️", "⚙️", "💧"];
  const WX_COL = ["#22a06b", "#e5484d", "#d97706", "#a1a1aa", "#3b82f6"];
  const SHENG = "#22a06b", KE = "#e5484d";
  function wuxing(svg) {
    const P = isEn() ? ["Wood", "Fire", "Earth", "Metal", "Water"] : ["木", "火", "土", "金", "水"];
    const REL = isEn()
      ? ["Self · Peers", "I generate · Output", "I control · Wealth", "Controls me · Officers", "Generates me · Seals"]
      : ["日主 · 比劫", "我生 · 食伤", "我克 · 财星", "克我 · 官杀", "生我 · 印枭"];
    let sel = 0;
    const R = 150, cx = 220, cy = 205, r = 44;
    svg.setAttribute("viewBox", "0 0 440 420");
    const pos = (i) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / 5; return [cx + R * Math.cos(a), cy + R * Math.sin(a)]; };
    function draw() {
      const c = C();
      svg.innerHTML = "";
      const defs = el("defs", {}, svg);
      [["g", SHENG], ["r", KE], ["f", c.line]].forEach(([id, col]) => {
        const m = el("marker", { id: "wx" + id, viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 6, markerHeight: 6, orient: "auto-start-reverse" }, defs);
        el("path", { d: "M0,0L10,5L0,10z", fill: col }, m);
      });
      const seg = (i, j, gap) => {
        const [x1, y1] = pos(i), [x2, y2] = pos(j);
        const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy), u = [dx / L, dy / L];
        return { x1: x1 + u[0] * gap, y1: y1 + u[1] * gap, x2: x2 - u[0] * gap, y2: y2 - u[1] * gap };
      };
      // 克：内接五角星 overcoming: inner star (+2)
      for (let i = 0; i < 5; i++) {
        const j = (i + 2) % 5, hot = i === sel || j === sel;
        el("line", { ...seg(i, j, r + 6), stroke: hot ? KE : c.line, "stroke-width": hot ? 3 : 1.4,
          "marker-end": `url(#wx${hot ? "r" : "f"})`, opacity: hot ? 1 : 0.9 }, svg);
      }
      // 生：外圈流动虚线 generating: flowing outer ring (+1)
      for (let i = 0; i < 5; i++) {
        const j = (i + 1) % 5, hot = i === sel || j === sel;
        el("line", { ...seg(i, j, r + 6), stroke: SHENG, "stroke-width": hot ? 3.2 : 1.8, "stroke-dasharray": "7 6",
          class: "wp-flow", opacity: hot ? 1 : 0.45, "marker-end": "url(#wxg)" }, svg);
      }
      for (let i = 0; i < 5; i++) {
        const [x, y] = pos(i), on = i === sel, d = (i - sel + 5) % 5;
        const g = el("g", { class: "wp-node" + (on ? " on" : ""), style: "cursor:pointer" }, svg);
        g.onclick = () => { sel = i; draw(); };
        el("circle", { cx: x, cy: y, r, fill: on ? "#eff6ff" : c.bg, stroke: WX_COL[i], "stroke-width": on ? 4 : 2.5 }, g);
        // English labels are too long for one line inside the circle: name, relation, group on three lines
        const en = isEn(), parts = REL[d].split(" · ");
        const t1 = el("text", { x, y: y - (en ? 11 : 4), "text-anchor": "middle", "font-size": en ? 14 : 19, "font-weight": 700, fill: c.fg }, g);
        t1.textContent = WX_EMOJI[i] + " " + P[i];
        (en ? parts : [REL[d]]).forEach((txt, k) => {
          const t = el("text", { x, y: y + (en ? 6 + k * 13 : 18), "text-anchor": "middle", "font-size": en ? (k ? 9.5 : 8.5) : 12,
            "font-weight": on || (en && k) ? 700 : 500, fill: on ? c.accent : c.muted }, g);
          t.textContent = txt;
        });
      }
    }
    draw();
  }

  /* ---------- 天干 × 十神：点一干为日主 ---------- */
  function stems(box) {
    const en = isEn();
    const S = "甲乙丙丁戊己庚辛壬癸".split("");
    const PY = ["jia", "yi", "bing", "ding", "wu", "ji", "geng", "xin", "ren", "gui"];
    const PN = en ? ["Wood", "Fire", "Earth", "Metal", "Water"] : ["木", "火", "土", "金", "水"];
    const G = en
      ? [["Companion", "Rob Wealth"], ["Eating God", "Hurting Officer"], ["Indirect Wealth", "Direct Wealth"], ["Seven Killings", "Direct Officer"], ["Indirect Resource", "Direct Resource"]]
      : [["比肩", "劫财"], ["食神", "伤官"], ["偏财", "正财"], ["七杀", "正官"], ["偏印", "正印"]];
    const REL = en ? ["same", "I gen.", "I overc.", "overc. me", "gen. me"] : ["同我", "我生", "我克", "克我", "生我"];
    let d = 0;
    function draw() {
      let html = `<div class="wp-tabbar"><span>${en ? "⚡ Click a stem to make it the day stem" : "⚡ 点任意一干，设为日主"}</span></div><div class="wp-stems">`;
      html += `<div></div>` + PN.map((n, f) => `<div class="hd">${WX_EMOJI[f]} ${n}</div>`).join("");
      for (const p of [0, 1]) {
        html += `<div class="hd">${p ? (en ? "yin" : "阴") : (en ? "yang" : "阳")}</div>`;
        for (let f = 0; f < 5; f++) {
          const i = 2 * f + p, on = i === d;
          const df = (f - Math.floor(d / 2) + 5) % 5, dp = (p - (d % 2) + 2) % 2;
          html += `<button class="st${on ? " on" : ""}" data-i="${i}" style="--c:${WX_COL[f]}"><b>${S[i]}</b>${en ? `<small>${PY[i]}</small>` : ""}<span>${on ? (en ? "Day stem" : "日主") : G[df][dp]}</span></button>`;
        }
      }
      html += `</div><div class="wp-legend">${en ? "Ten-God role = phase difference × polarity match: " : "十神 = 五行差 × 阴阳同异："}<b>${REL[0]}…${REL[4]}</b> × <b>${en ? "same / diff." : "同 / 异"}</b></div>`;
      box.innerHTML = html;
      box.querySelectorAll("button.st").forEach((b) => (b.onclick = () => { d = +b.dataset.i; draw(); }));
    }
    draw();
  }

  /* ---------- 五行关系表：(他 − 我) mod 5 ---------- */
  function wxTable(box) {
    const en = isEn();
    const N = en ? ["Wood", "Fire", "Earth", "Metal", "Water"] : ["木", "火", "土", "金", "水"];
    const R = en ? ["same", "generates", "controls", "controlled by", "generated by"] : ["同", "生", "克", "被克", "被生"];
    const RC = ["#a1a1aa", "#22a06b", "#e5484d", "#e5484d", "#22a06b"];
    let sel = 0;
    function draw() {
      let h = `<div class="wp-tabbar"><span>${en ? "⚡ Click a row: relation = (column − row) mod 5" : "⚡ 点任意一行：关系 = (列 − 行) mod 5"}</span></div><div class="wp-wxt">`;
      h += `<div class="hd">${en ? "me \\ other" : "我 \\ 他"}</div>` + N.map((n, j) => `<div class="hd">${WX_EMOJI[j]} ${n}</div>`).join("");
      for (let i = 0; i < 5; i++) {
        h += `<button class="rh${i === sel ? " on" : ""}" data-i="${i}" style="--c:${WX_COL[i]}">${WX_EMOJI[i]} ${N[i]}</button>`;
        for (let j = 0; j < 5; j++) {
          const d = (j - i + 5) % 5;
          h += `<div class="c${i === sel ? " on" : ""}${d === 3 || d === 4 ? " inv" : ""}" style="--c:${RC[d]}"><b>${R[d]}</b><small>+${d}</small></div>`;
        }
      }
      h += `</div><div class="wp-legend">${en
        ? "Every row is a cyclic shift of the first: the table is the subtraction table of Z₅"
        : "每一行都是第一行的循环平移：这张表就是 Z₅ 的减法表"}</div>`;
      box.innerHTML = h;
      box.querySelectorAll("button.rh").forEach((b) => (b.onclick = () => { sel = +b.dataset.i; draw(); }));
    }
    draw();
  }

  function heroPlay(box) {
    const en = isEn();
    box.innerHTML = `<div class="wp-tabbar"><span>${en ? "⚡ Click a phase to see the other four from its point of view" : "⚡ 点任意一行，设为日主"}</span></div>
      <svg data-fig="wuxing"></svg><div class="wp-legend">${en
        ? "Green outer ring: generating, +1 ｜ red inner star: controlling, +2"
        : "绿色流动虚线 = 顺位 +1 相生 ｜ 红色内接五角星 = 隔位 +2 相克"}</div>`;
  }

  function init(root) {
    root.querySelectorAll("[data-fig=hero-play]").forEach(heroPlay);
    root.querySelectorAll("[data-fig=stems]").forEach(stems);
    root.querySelectorAll("[data-fig=wx-table]").forEach(wxTable);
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
