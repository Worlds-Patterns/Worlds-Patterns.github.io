/* 互动关卡：每一关是一个小挑战，通关后揭晓背后的结构。
   Play: each level is a small challenge; finishing it reveals the structure behind it. */
(function () {
  const SVGNS = "http://www.w3.org/2000/svg";
  const EN = () => (document.documentElement.lang || "").startsWith("en");
  const T = (zh, en) => (EN() ? en : zh);
  const el = (t, a = {}, p) => { const e = document.createElementNS(SVGNS, t); for (const k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; };
  const h = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const rnd = (n) => Math.floor(Math.random() * n);
  const css = (v, d) => getComputedStyle(document.body).getPropertyValue(v).trim() || d;
  const COL = () => ({ fg: css("--md-default-fg-color", "#18181b"), faint: css("--wp-faint", "#a1a1aa"), line: css("--wp-line", "#e4e4e7"),
    accent: css("--md-accent-fg-color", "#4f46e5"), warm: css("--wp-warm", "#b45309"), bg: css("--md-default-bg-color", "#fff") });

  /* ---------------- 数据 data ---------------- */
  const STEMS = "甲乙丙丁戊己庚辛壬癸".split("");
  const STEMS_PY = ["Jia", "Yi", "Bing", "Ding", "Wu", "Ji", "Geng", "Xin", "Ren", "Gui"];
  const STEMS_PR = ["[jyah]", "[ee]", "[beeng]", "[deeng]", "[woo]", "[jee]", "[guhng]", "[sheen]", "[ruhn]", "[gway]"];
  const BRANCHES = "子丑寅卯辰巳午未申酉戌亥".split("");
  const BRANCHES_PY = ["Zi", "Chou", "Yin", "Mao", "Chen", "Si", "Wu", "Wei", "Shen", "You", "Xu", "Hai"];
  const BRANCHES_PR = ["[dzuh]", "[choh]", "[yeen]", "[maow]", "[chuhn]", "[ssuh]", "[woo]", "[way]", "[shuhn]", "[yoh]", "[shyoo]", "[high]"];
  const PH = () => (EN() ? ["Mu 木", "Huo 火", "Tu 土", "Jin 金", "Shui 水"] : "木火土金水".split(""));
  const PH_COL = ["#22a06b", "#e5484d", "#d97706", "#8a8a92", "#3b82f6"];
  const PH_EMOJI = ["🌿", "🔥", "⛰️", "⚙️", "💧"];
  const REL = () => EN() ? ["same", "I generate", "I control", "controls me", "generates me"] : ["同类", "我生", "我克", "克我", "生我"];
  const GODS_ZH = [["比肩", "劫财"], ["食神", "伤官"], ["偏财", "正财"], ["七杀", "正官"], ["偏印", "正印"]];
  const GODS_EN = [["Bijian 比肩", "Jiecai 劫财"], ["Shishen 食神", "Shangguan 伤官"], ["Piancai 偏财", "Zhengcai 正财"], ["Qisha 七杀", "Zhengguan 正官"], ["Pianyin 偏印", "Zhengyin 正印"]];
  const GODS = () => (EN() ? GODS_EN : GODS_ZH);
  const stemName = (i) => EN() ? `${STEMS_PY[i]} ${STEMS[i]}` : STEMS[i];
  const branchName = (i) => EN() ? `${BRANCHES_PY[i]} ${BRANCHES[i]}` : BRANCHES[i];
  const pol = (i) => i % 2;            // 0 yang, 1 yin
  const phase = (i) => Math.floor(i / 2);
  const polName = (p) => (p ? T("阴", "yin 阴") : T("阳", "yang 阳"));

  const TRI = { "111": ["乾", "☰", "Qian 乾"], "110": ["兑", "☱", "Dui 兑"], "101": ["离", "☲", "Li 离"], "100": ["震", "☳", "Zhen 震"],
                "011": ["巽", "☴", "Xun 巽"], "010": ["坎", "☵", "Kan 坎"], "001": ["艮", "☶", "Gen 艮"], "000": ["坤", "☷", "Kun 坤"] };
  const triName = (k) => `${TRI[k][1]} ${EN() ? TRI[k][2] : TRI[k][0]}`;

  /* ---------------- 进度 progress ---------------- */
  const STORE = "wp-play-v1";
  const LEVELS = ["cube", "wuxing", "gods", "jiazi"];
  const load = () => { try { return JSON.parse(localStorage.getItem(STORE)) || {}; } catch (e) { return {}; } };
  const save = (s) => { try { localStorage.setItem(STORE, JSON.stringify(s)); } catch (e) {} };
  function finish(level, stars) {
    const s = load(); s[level] = Math.max(s[level] || 0, stars); save(s); renderProgress();
  }
  function renderProgress() {
    document.querySelectorAll("[data-play=progress]").forEach((box) => {
      const s = load();
      const names = EN() ? ["Trigram walk", "Two steps round the cycle", "One table", "Sixty pairs"] : ["一爻之变", "隔一相克", "一张表", "六十配对"];
      box.innerHTML = "";
      LEVELS.forEach((k, i) => {
        const st = s[k] || 0;
        const a = h("a", "wp-chip" + (st ? " done" : ""), `<span class="no">${i + 1}</span>${names[i]}<span class="stars">${"★".repeat(st)}${"☆".repeat(3 - st)}</span>`);
        a.href = "#lv-" + k;
        box.appendChild(a);
      });
      const total = LEVELS.reduce((n, k) => n + (s[k] ? 1 : 0), 0);
      box.appendChild(h("span", "wp-found", T(`已发现 ${total} / 4 条结构`, `${total} of 4 structures found`)));
    });
  }

  /* 通用关卡外壳 level shell */
  function shell(root, key) {
    root.innerHTML = "";
    const stage = h("div", "wp-stage");
    const status = h("div", "wp-status");
    const ctrl = h("div", "wp-ctrl");
    const reveal = h("div", "wp-reveal");
    root.append(stage, status, ctrl, reveal);
    return { stage, status, ctrl, reveal };
  }
  function bump(node, cls) { node.classList.remove(cls); void node.offsetWidth; node.classList.add(cls); }
  function starsFor(score, n) { return score === n ? 3 : score >= Math.ceil(n * 0.7) ? 2 : 1; }
  function showReveal(box, title, body, stars) {
    box.innerHTML = `<div class="wp-reveal-head"><span>${T("发现", "What you found")}</span><span class="stars">${"★".repeat(stars)}${"☆".repeat(3 - stars)}</span></div><h4>${title}</h4>${body}`;
    box.classList.add("open");
    if (window.renderMathInElement) renderMathInElement(box, { delimiters: [{ left: "$", right: "$", display: false }] });
  }
  function button(label, cls, fn) { const b = h("button", "wp-btn " + (cls || ""), label); b.type = "button"; b.onclick = fn; return b; }

  /* ================= 第 1 关 八卦·一爻之变 ================= */
  function levelCube(root) {
    const ui = shell(root, "cube");
    const ROUNDS = 5;
    let round, cur, target, moves, path, optimal;
    const key = (b) => b.join("");
    const dist = (a, b) => a.reduce((n, x, i) => n + (x !== b[i]), 0);
    const proj = ([x, y, z]) => [70 + x * 160 + y * 75, 300 - y * 75 - z * 190];

    const left = h("div", "wp-cube-left"), right = h("div", "wp-cube-right");
    const lines = h("div", "wp-lines"), info = h("div", "wp-cube-info");
    left.append(lines, info);
    const svg = el("svg", { viewBox: "0 0 420 340" }); right.appendChild(svg);
    ui.stage.classList.add("wp-two"); ui.stage.append(left, right);

    function start() { round = 0; optimal = 0; cur = [1, 0, 0]; ui.reveal.classList.remove("open"); next(); }
    function next() {
      round++; moves = 0; path = [key(cur)];
      if (round === 3) target = cur.map((b) => 1 - b);              // 必有一题是错卦 one round is always the complement
      else { do { target = [rnd(2), rnd(2), rnd(2)]; } while (dist(cur, target) < 2 && round !== 1 || key(target) === key(cur)); }
      ui.ctrl.innerHTML = "";
      draw(); say(T(`第 ${round}/${ROUNDS} 题：从 ${triName(key(cur))} 走到 ${triName(key(target))}，每次只能改一爻。`,
                    `Round ${round}/${ROUNDS}: get from ${triName(key(cur))} to ${triName(key(target))}, changing one line at a time.`));
    }
    function say(t) { ui.status.innerHTML = t; }
    function flip(i) {
      if (key(cur) === key(target)) return;
      cur = cur.slice(); cur[i] ^= 1; moves++; path.push(key(cur)); draw();
      if (key(cur) === key(target)) {
        const best = dist(path[0].split("").map(Number), target);
        const ok = moves === best; if (ok) optimal++;
        say(T(`到达 ${triName(key(cur))}！用了 ${moves} 步，最少需要 ${best} 步。${ok ? "✓ 最优" : ""}`,
              `Reached ${triName(key(cur))} in ${moves} moves; the minimum is ${best}. ${ok ? "✓ optimal" : ""}`));
        bump(ui.status, ok ? "good" : "meh");
        ui.ctrl.innerHTML = "";
        if (round < ROUNDS) ui.ctrl.appendChild(button(T("下一题 →", "Next →"), "primary", next));
        else {
          const st = starsFor(optimal, ROUNDS);
          finish("cube", st);
          ui.ctrl.appendChild(button(T("再玩一次", "Play again"), "", start));
          showReveal(ui.reveal, T("最少步数 = 两卦不同的爻数", "Minimum moves = number of differing lines"),
            T(`<p>每改一爻，就是沿立方体走一条棱。从一卦到另一卦，至少要走的步数正好等于两卦<b>不同的爻数</b>，数学上叫汉明距离。</p>
               <p>第 3 题的目标是起点的<b>错卦</b>：三爻全不同，要走满 3 步。它在立方体的对角，是离起点最远的一卦。</p>
               <p>你这一关 ${ROUNDS} 题中有 ${optimal} 题走出了最优解。<a href="../concepts/bagua/">→ 八卦的形式结构</a></p>`,
              `<p>Changing one line moves along one edge of the cube. The fewest moves between two trigrams is exactly the <b>number of lines in which they differ</b>, their Hamming distance.</p>
               <p>Round 3's target was the starting trigram's <b>complement</b>: all three lines differ, so it takes 3 moves. It sits at the opposite corner of the cube, as far away as possible.</p>
               <p>You found the optimal route in ${optimal} of ${ROUNDS} rounds. <a href="../concepts/bagua/">→ The trigrams, formally</a></p>`), st);
        }
      }
    }
    function draw() {
      const c = COL();
      lines.innerHTML = "";
      cur.forEach((b, i) => { const y = h("span", "wp-yao big " + (b ? "y" : "n")); y.title = T(["初爻", "二爻", "三爻"][i], ["bottom", "middle", "top"][i]); y.onclick = () => flip(i); lines.appendChild(y); });
      info.innerHTML = `<div class="wp-big">${triName(key(cur))}</div><div class="wp-hint">${T("点爻线来改变它", "Click a line to flip it")}</div>
        <div class="wp-meter">${T("步数", "Moves")} <b>${moves}</b></div>`;
      svg.innerHTML = "";
      const vs = Object.keys(TRI);
      vs.forEach((a) => vs.forEach((b) => { if (a < b && dist(a.split(""), b.split("")) === 1) {
        const [x1, y1] = proj(a.split("").map(Number)), [x2, y2] = proj(b.split("").map(Number));
        el("line", { x1, y1, x2, y2, stroke: c.line, "stroke-width": 1.2 }, svg); } }));
      for (let i = 1; i < path.length; i++) {
        const [x1, y1] = proj(path[i - 1].split("").map(Number)), [x2, y2] = proj(path[i].split("").map(Number));
        el("line", { x1, y1, x2, y2, stroke: c.accent, "stroke-width": 3, "stroke-linecap": "round", class: "wp-trail" }, svg);
      }
      const tk = key(target), ck = key(cur);
      vs.forEach((v) => {
        const [x, y] = proj(v.split("").map(Number));
        if (v === tk) { el("circle", { cx: x, cy: y, r: 14, fill: "none", stroke: c.warm, "stroke-width": 2, class: "wp-pulse" }, svg); }
        el("circle", { cx: x, cy: y, r: v === ck ? 9 : 5, fill: v === ck ? c.accent : c.bg, stroke: v === ck ? c.accent : c.faint, "stroke-width": 1.5 }, svg);
        const t = el("text", { x: x + 13, y: y - 8, "font-size": 14, fill: v === tk ? c.warm : v === ck ? c.accent : c.fg, "font-weight": v === tk || v === ck ? 700 : 400 }, svg);
        t.textContent = triName(v);
      });
    }
    start();
  }

  /* ================= 第 2 关 五行·隔一相克 ================= */
  function levelWuxing(root) {
    const ui = shell(root, "wuxing");
    const N = 10;
    let q, score, a, b, answered;
    const left = h("div"), right = h("div");
    const prompt = h("div", "wp-prompt"), opts = h("div", "wp-opts");
    left.append(prompt, opts);
    const svg = el("svg", { viewBox: EN() ? "-70 -10 540 370" : "0 -10 400 370" }); right.appendChild(svg);
    ui.stage.classList.add("wp-two"); ui.stage.append(left, right);
    const R = 130, cx = 200, cy = 175;
    const pos = (i) => { const t = -Math.PI / 2 + (i * 2 * Math.PI) / 5; return [cx + R * Math.cos(t), cy + R * Math.sin(t)]; };

    function start() { q = 0; score = 0; ui.reveal.classList.remove("open"); next(); }
    function next() {
      q++; answered = false; a = rnd(5); b = Math.random() < 0.1 ? a : (a + 1 + rnd(4)) % 5;
      ui.ctrl.innerHTML = "";
      prompt.innerHTML = T(`第 ${q}/${N} 题 · 得分 ${score}<div class="wp-q">从 <b style="color:${PH_COL[a]}">${PH_EMOJI[a]}${PH()[a]}</b> 看 <b style="color:${PH_COL[b]}">${PH_EMOJI[b]}${PH()[b]}</b>，是什么关系？</div>`,
                           `Question ${q}/${N} · score ${score}<div class="wp-q">Seen from <b style="color:${PH_COL[a]}">${PH_EMOJI[a]} ${PH()[a]}</b>, what is <b style="color:${PH_COL[b]}">${PH_EMOJI[b]} ${PH()[b]}</b>?</div>`);
      opts.innerHTML = "";
      [1, 2, 3, 4, 0].forEach((k) => opts.appendChild(button(REL()[k], "", () => answer(k))));
      ui.status.innerHTML = T("提示：外圈箭头是相生。", "Hint: the outer arrows are the generating cycle.");
      draw(-1);
    }
    function answer(k) {
      if (answered) return; answered = true;
      const d = (b - a + 5) % 5, ok = k === d; if (ok) score++;
      [...opts.children].forEach((btn, i) => { const kk = [1, 2, 3, 4, 0][i]; if (kk === d) btn.classList.add("right"); else if (kk === k) btn.classList.add("wrong"); });
      ui.status.innerHTML = (ok ? "✓ " : "✗ ") + T(`顺着相生方向，从${PH()[a]}数到${PH()[b]}要走 <b>${d}</b> 步 → ${REL()[d]}。`,
                                                    `Counting along the generating cycle from ${PH()[a]} to ${PH()[b]} takes <b>${d}</b> step(s) → ${REL()[d]}.`);
      bump(ui.status, ok ? "good" : "bad");
      draw(d);
      if (q < N) ui.ctrl.appendChild(button(T("下一题 →", "Next →"), "primary", next));
      else {
        const st = starsFor(score, N); finish("wuxing", st);
        ui.ctrl.appendChild(button(T("再玩一次", "Play again"), "", start));
        showReveal(ui.reveal, T("相克 = 隔一个的相生", "Controlling = two steps along the generating cycle"),
          T(`<p>只要顺着相生的方向数步数：1 步是「我生」，2 步是「我克」，3 步是「克我」，4 步是「生我」，0 步是同类。</p>
             <p>所以五行的生克不是十条要死记的规则，而是一个五阶循环上的两种走法：生是 $+1$，克是 $+2$（mod 5）。古人说「隔一相克」，说的就是这件事。</p>
             <p>你答对了 ${score}/${N} 题。<a href="../concepts/wuxing/">→ 五行的形式结构</a></p>`,
            `<p>Count steps along the generating cycle: 1 step is "I generate", 2 is "I control", 3 is "controls me", 4 is "generates me", and 0 is the same phase.</p>
             <p>So the relations are not ten separate rules to memorize. They are two step sizes on a cycle of five: generating is $+1$ and controlling is $+2$ (mod 5). The traditional formula 隔一相克 says exactly this. <a href="../concepts/wuxing/">→ Wuxing, formally</a></p>`), st);
      }
    }
    function draw(d) {
      const c = COL(); svg.innerHTML = "";
      const defs = el("defs", {}, svg);
      const m = el("marker", { id: "pm", viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" }, defs);
      el("path", { d: "M0,0L10,5L0,10z", fill: c.faint }, m);
      const m2 = el("marker", { id: "pm2", viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" }, defs);
      el("path", { d: "M0,0L10,5L0,10z", fill: "#22a06b" }, m2);
      for (let i = 0; i < 5; i++) {
        const j = (i + 1) % 5, [x1, y1] = pos(i), [x2, y2] = pos(j);
        const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy), u = [dx / L, dy / L], r = 28;
        const onPath = d > 0 && ((i - a + 5) % 5) < d;
        el("line", { x1: x1 + u[0] * r, y1: y1 + u[1] * r, x2: x2 - u[0] * r, y2: y2 - u[1] * r, stroke: onPath ? "#22a06b" : c.line,
          "stroke-width": onPath ? 3 : 1.4, "marker-end": `url(#${onPath ? "pm2" : "pm"})`, class: onPath ? "wp-trail" : "" }, svg);
      }
      for (let i = 0; i < 5; i++) {
        const [x, y] = pos(i), hi = i === a || i === b;
        el("circle", { cx: x, cy: y, r: 25, fill: i === a ? PH_COL[i] : c.bg, stroke: PH_COL[i], "stroke-width": hi ? 3 : 1.5 }, svg);
        const t = el("text", { x, y: y + (EN() ? 4 : 7), "text-anchor": "middle", "font-size": EN() ? 10.5 : 16, "font-weight": 700, fill: i === a ? "#fff" : c.fg }, svg);
        t.textContent = PH_EMOJI[i] + (EN() ? " " : "") + PH()[i];
        if (d > 0 && i !== a && ((i - a + 5) % 5) <= d) {
          const s = el("text", { x: x + (x < cx ? -32 : 32), y: y - 20, "text-anchor": x < cx ? "end" : "start", "font-size": 13, fill: c.accent, "font-weight": 700 }, svg);
          s.textContent = String((i - a + 5) % 5);
        }
      }
    }
    start();
  }

  /* ================= 第 3 关 十神·一张表 ================= */
  function levelGods(root) {
    const ui = shell(root, "gods");
    const N = 10;
    let q, score, d, x, answered, lens = false;
    const top = h("div", "wp-gods-top"), table = h("div", "wp-gods-table");
    ui.stage.append(top, table);
    function start() { q = 0; score = 0; ui.reveal.classList.remove("open"); next(); }
    function stemCard(i, label) {
      return `<div class="wp-stem"><div class="lab">${label}</div><div class="ch" style="color:${PH_COL[phase(i)]}">${STEMS[i]}</div>
        <div class="py">${EN() ? `${STEMS_PY[i]} ${STEMS_PR[i]}` : ""}</div>
        <div class="lens ${lens ? "on" : ""}">${polName(pol(i))} · ${PH()[phase(i)]}</div></div>`;
    }
    function next() {
      q++; answered = false; d = rnd(10); x = rnd(10);
      ui.ctrl.innerHTML = "";
      renderTop(); renderTable();
      ui.status.innerHTML = T(`第 ${q}/${N} 题 · 得分 ${score} · 「${STEMS[x]}」是日主「${STEMS[d]}」的哪一个十神？`,
                              `Question ${q}/${N} · score ${score} · Relative to the day stem ${stemName(d)}, which of the ten roles is ${stemName(x)}?`);
    }
    function renderTop() {
      top.innerHTML = stemCard(d, T("日主", "Day stem")) + `<div class="wp-vs">→</div>` + stemCard(x, T("另一干", "Other stem"));
      const t = button(lens ? T("关闭透镜", "Hide hint") : T("打开透镜：显示阴阳与五行", "Show hint: polarity and Wuxing"), "small", () => { lens = !lens; renderTop(); });
      top.appendChild(t);
    }
    function renderTable() {
      table.innerHTML = "";
      const head = h("div", "row head");
      head.append(h("div", "rh", T("五行关系", "Phase relation")), h("div", "", T("阴阳相同", "Same polarity")), h("div", "", T("阴阳不同", "Different polarity")));
      table.appendChild(head);
      const rel = EN() ? ["same phase (+0)", "I generate (+1)", "I control (+2)", "controls me (+3)", "generates me (+4)"] : ["同我", "我生", "我克", "克我", "生我"];
      for (let r = 0; r < 5; r++) {
        const row = h("div", "row");
        row.appendChild(h("div", "rh", `<span class="k">${r}</span> ${rel[r]}`));
        for (let p = 0; p < 2; p++) { const b = button(GODS()[r][p], "cell", () => answer(r, p)); b.dataset.r = r; b.dataset.p = p; row.appendChild(b); }
        table.appendChild(row);
      }
    }
    function answer(r, p) {
      if (answered) return; answered = true;
      const rr = (phase(x) - phase(d) + 5) % 5, pp = (pol(x) - pol(d) + 2) % 2, ok = r === rr && p === pp; if (ok) score++;
      table.querySelectorAll("button.cell").forEach((b) => {
        if (+b.dataset.r === rr && +b.dataset.p === pp) b.classList.add("right"); else if (+b.dataset.r === r && +b.dataset.p === p) b.classList.add("wrong");
      });
      ui.status.innerHTML = (ok ? "✓ " : "✗ ") + T(
        `${STEMS[d]}是${polName(pol(d))}${PH()[phase(d)]}，${STEMS[x]}是${polName(pol(x))}${PH()[phase(x)]}：五行差 <b>${rr}</b> 步，阴阳${pp ? "不同" : "相同"} → <b>${GODS()[rr][pp]}</b>。`,
        `${stemName(d)} is ${polName(pol(d))} ${PH()[phase(d)]}, ${stemName(x)} is ${polName(pol(x))} ${PH()[phase(x)]}: phase difference <b>${rr}</b>, polarity ${pp ? "different" : "same"} → <b>${GODS()[rr][pp]}</b>.`);
      bump(ui.status, ok ? "good" : "bad");
      if (q < N) ui.ctrl.appendChild(button(T("下一题 →", "Next →"), "primary", next));
      else {
        const st = starsFor(score, N); finish("gods", st);
        ui.ctrl.appendChild(button(T("再玩一次", "Play again"), "", start));
        showReveal(ui.reveal, T("一百格的表，其实只有十格", "The 100-cell table has only 10 distinct cells"),
          T(`<p>传统上，十神要按十个日干各背一张表，一共 100 格。可你刚才点的这张 5 × 2 的表就是全部：只需要看两件事，<b>五行差几步</b>、<b>阴阳同不同</b>。</p>
             <p>用数学说，把天干看成 $\\mathbb{Z}_2 \\times \\mathbb{Z}_5$（阴阳 × 五行），十神就是两干之差。</p>
             <p>你答对了 ${score}/${N} 题。<a href="../concepts/ganzhi/">→ 干支的形式结构</a></p>`,
            `<p>Traditionally the ten roles are memorized as a separate table for each of the ten day stems: 100 cells. The 5 × 2 table you just used contains all of it. Only two things matter: <b>the phase difference</b> and <b>whether the polarities match</b>.</p>
             <p>In mathematical terms: treat the stems as $\\mathbb{Z}_2 \\times \\mathbb{Z}_5$ (polarity × phase), and a stem's relational role is just its difference from the day stem.</p>
             <p>You scored ${score}/${N}. <a href="../concepts/ganzhi/">→ Ganzhi 干支, formally</a></p>`), st);
      }
    }
    start();
  }

  /* ================= 第 4 关 六十甲子·配对 ================= */
  function levelJiazi(root) {
    const ui = shell(root, "jiazi");
    const N = 12;
    let q, score, s, b, answered;
    const card = h("div", "wp-pair"), opts = h("div", "wp-opts row");
    const grid = h("div", "wp-jz-grid");
    ui.stage.append(card, opts, grid);
    const seen = new Set();
    function start() { q = 0; score = 0; seen.clear(); ui.reveal.classList.remove("open"); drawGrid(); next(); }
    function next() {
      q++; answered = false;
      do { s = rnd(10); b = rnd(12); } while (seen.has(s + "," + b) || ((s % 2 === b % 2) !== (q % 2 === 1) && Math.random() < 0.8));
      seen.add(s + "," + b);
      card.innerHTML = `<div class="ch"><span style="color:${PH_COL[phase(s)]}">${STEMS[s]}</span>${BRANCHES[b]}</div>${EN() ? `<div class="py">${STEMS_PY[s]} ${STEMS_PR[s]} – ${BRANCHES_PY[b]} ${BRANCHES_PR[b]}</div>` : ""}`;
      opts.innerHTML = "";
      opts.append(button(T("在六十甲子中", "In the 60-cycle"), "", () => answer(true)), button(T("不存在", "Never occurs"), "", () => answer(false)));
      ui.ctrl.innerHTML = "";
      ui.status.innerHTML = T(`第 ${q}/${N} 题 · 得分 ${score} · 干支纪年从甲子开始，天干、地支同时往前走一格。这个组合会出现吗？`,
                              `Question ${q}/${N} · score ${score} · The cycle starts at Jia-Zi 甲子 and advances stem and branch together, one step at a time. Does this pair ever occur?`);
    }
    function answer(yes) {
      if (answered) return; answered = true;
      const real = s % 2 === b % 2, ok = yes === real; if (ok) score++;
      [...opts.children].forEach((btn, i) => { if ((i === 0) === real) btn.classList.add("right"); else btn.classList.add("wrong"); });
      ui.status.innerHTML = (ok ? "✓ " : "✗ ") + T(`${STEMS[s]}是${polName(s % 2)}干（第 ${s + 1} 个），${BRANCHES[b]}是${polName(b % 2)}支（第 ${b + 1} 个）：${real ? "奇偶相同，会出现" : "奇偶不同，永远不会出现"}。`,
        `${stemName(s)} is a ${polName(s % 2)} stem (no. ${s + 1}); ${branchName(b)} is a ${polName(b % 2)} branch (no. ${b + 1}): ${real ? "same parity, so it occurs" : "different parity, so it never occurs"}.`);
      bump(ui.status, ok ? "good" : "bad");
      mark(s, b, real);
      if (q < N) ui.ctrl.appendChild(button(T("下一题 →", "Next →"), "primary", next));
      else {
        const st = starsFor(score, N); finish("jiazi", st);
        ui.ctrl.appendChild(button(T("再玩一次", "Play again"), "", start));
        ui.ctrl.appendChild(button(T("显示全部 120 格", "Show all 120 cells"), "", () => { for (let i = 0; i < 10; i++) for (let j = 0; j < 12; j++) mark(i, j, i % 2 === j % 2); }));
        showReveal(ui.reveal, T("120 种组合，只有一半会出现", "Of 120 pairs, only half ever occur"),
          T(`<p>天干每 10 年一轮，地支每 12 年一轮，两者同时前进，所以干支的奇偶永远一致：阳干只配阳支，阴干只配阴支。有「甲子」，却永远没有「甲丑」。</p>
             <p>10 × 12 = 120 种组合里只有 60 种会出现，60 正是 10 和 12 的最小公倍数。用数学说，六十甲子是 $\\mathbb{Z}_{10} \\times \\mathbb{Z}_{12}$ 中「奇偶相同」的那个子群。</p>
             <p>你答对了 ${score}/${N} 题。<a href="../concepts/ganzhi/">→ 干支的形式结构</a></p>`,
            `<p>The stems cycle every 10 years and the branches every 12, advancing together, so their parity always agrees: yang 阳 stems pair only with yang branches, yin 阴 with yin. Jia-Zi 甲子 occurs; Jia-Chou 甲丑 never does.</p>
             <p>Only 60 of the 10 × 12 = 120 pairs occur, and 60 is the least common multiple of 10 and 12. In group terms, the sexagenary cycle is the "same parity" subgroup of $\\mathbb{Z}_{10} \\times \\mathbb{Z}_{12}$.</p>
             <p>You scored ${score}/${N}. <a href="../concepts/ganzhi/">→ Ganzhi 干支, formally</a></p>`), st);
      }
    }
    function drawGrid() {
      grid.innerHTML = "";
      grid.appendChild(h("div", "c corner", ""));
      for (let j = 0; j < 12; j++) grid.appendChild(h("div", "c hd", BRANCHES[j]));
      for (let i = 0; i < 10; i++) {
        grid.appendChild(h("div", "c hd", STEMS[i]));
        for (let j = 0; j < 12; j++) { const c = h("div", "c cell"); c.id = `jz-${i}-${j}`; grid.appendChild(c); }
      }
    }
    function mark(i, j, real) { const c = document.getElementById(`jz-${i}-${j}`); if (c) { c.classList.add(real ? "yes" : "no"); c.textContent = real ? "●" : "×"; } }
    start();
  }

  const MAP = { cube: levelCube, wuxing: levelWuxing, gods: levelGods, jiazi: levelJiazi };
  function init(root) {
    renderProgress();
    root.querySelectorAll("[data-play-level]").forEach((n) => MAP[n.dataset.playLevel] && MAP[n.dataset.playLevel](n));
    root.querySelectorAll("[data-play=reset]").forEach((b) => b.onclick = (e) => { e.preventDefault(); save({}); renderProgress(); });
  }
  if (window.document$) document$.subscribe(({ body }) => init(body));
  else document.addEventListener("DOMContentLoaded", () => init(document.body));
})();
