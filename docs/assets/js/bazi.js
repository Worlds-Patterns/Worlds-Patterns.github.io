/* 把生日换算成四柱八字：纯历法计算，在浏览器里完成，不上传。
   Birth date -> four pillars. Calendar arithmetic only; nothing leaves the browser.

   约定 conventions (stated on the page as well):
   - 年柱在立春换年，月柱按十二「节」换月：都由太阳黄经决定（立春 = 315°，之后每 30° 一个月）。
   - 太阳黄经用 Meeus《天文算法》第 25 章的低精度公式，误差约 0.01°（约 15 分钟）；
     离交节不到 0.03° 时页面会提示「临界」。
   - 日柱按儒略日数 mod 60；23:00 起算次日（子初换日）。
   - 时柱按钟表时间，每两小时一个时辰；不做真太阳时校正。 */
(function (root) {
  const STEMS = "甲乙丙丁戊己庚辛壬癸", BRANCHES = "子丑寅卯辰巳午未申酉戌亥";
  const rad = Math.PI / 180;
  const mod = (a, n) => ((a % n) + n) % n;

  /* Julian day number of a Gregorian calendar date (at noon). */
  function jdn(y, m, d) {
    const a = Math.floor((14 - m) / 12), yy = y + 4800 - a, mm = m + 12 * a - 3;
    return d + Math.floor((153 * mm + 2) / 5) + 365 * yy + Math.floor(yy / 4) - Math.floor(yy / 100) + Math.floor(yy / 400) - 32045;
  }

  /* Apparent longitude of the sun in degrees, for a Julian date in UT. */
  function sunLongitude(jd) {
    const T = (jd - 2451545.0) / 36525;
    const L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T;
    const M = (357.52911 + 35999.05029 * T - 0.0001537 * T * T) * rad;
    const C = (1.914602 - 0.004817 * T - 0.000014 * T * T) * Math.sin(M) + (0.019993 - 0.000101 * T) * Math.sin(2 * M) + 0.000289 * Math.sin(3 * M);
    const omega = (125.04 - 1934.136 * T) * rad;
    return mod(L0 + C - 0.00569 - 0.00478 * Math.sin(omega), 360);
  }

  /* input: local civil date and time, and the UTC offset in hours of the place of birth.
     hour may be null (unknown): the hour pillar is then left out and noon is used for the sun. */
  function pillars(y, m, d, hour, minute, tz) {
    const known = hour != null;
    const hh = known ? hour : 12, mi = known ? minute || 0 : 0;
    const jdLocalNoon = jdn(y, m, d);
    const jdUT = jdLocalNoon - 0.5 + (hh + mi / 60 - tz) / 24;
    const lon = sunLongitude(jdUT);
    const mIdx = Math.floor(mod(lon - 315, 360) / 30);          // 0 = 寅月 … 11 = 丑月
    const toTerm = Math.min(mod(lon - 315, 30), 30 - mod(lon - 315, 30));   // degrees to the nearest month boundary
    const solarYear = m <= 2 && mIdx >= 10 ? y - 1 : y;
    const ys = mod(solarYear - 4, 10), yb = mod(solarYear - 4, 12);
    const mb = mod(mIdx + 2, 12), ms = mod((ys % 5) * 2 + 2 + mIdx, 10);
    const late = known && hh >= 23;                                // 子初换日
    const dayJdn = jdLocalNoon + (late ? 1 : 0);
    const dIdx = mod(dayJdn + 49, 60), ds = dIdx % 10, db = dIdx % 12;
    const out = { year: [ys, yb], month: [ms, mb], day: [ds, db], hour: null, lon, mIdx, toTerm, solarYear, dayJdn, dIdx, late };
    if (known) {
      const hb = mod(Math.floor((hh + 1) / 2), 12);
      out.hour = [mod((ds % 5) * 2 + hb, 10), hb];
    }
    return out;
  }

  const name = (p) => STEMS[p[0]] + BRANCHES[p[1]];
  const ZH_WX = [4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4];   // branch -> phase (子水 丑土 寅木 卯木 辰土 巳火 午火 未土 申金 酉金 戌土 亥水)
  const STEM_PY = ["Jia", "Yi", "Bing", "Ding", "Wu", "Ji", "Geng", "Xin", "Ren", "Gui"];
  const BRANCH_PY = ["Zi", "Chou", "Yin", "Mao", "Chen", "Si", "Wu", "Wei", "Shen", "You", "Xu", "Hai"];
  const MONTHS_SHORT_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const MONTH_START = ["立春", "惊蛰", "清明", "立夏", "芒种", "小暑", "立秋", "白露", "寒露", "立冬", "大雪", "小寒"];
  const MONTH_START_EN = ["Start of Spring (Lichun)", "Awakening of Insects (Jingzhe)", "Clear and Bright (Qingming)", "Start of Summer (Lixia)", "Grain in Ear (Mangzhong)", "Minor Heat (Xiaoshu)",
    "Start of Autumn (Liqiu)", "White Dew (Bailu)", "Cold Dew (Hanlu)", "Start of Winter (Lidong)", "Major Snow (Daxue)", "Minor Cold (Xiaohan)"];
  const stemEn = (i) => `${STEM_PY[i]} ${STEMS[i]}`;
  const branchEn = (i) => `${BRANCH_PY[i]} ${BRANCHES[i]}`;
  const pillarEn = (p) => `${STEM_PY[p[0]]}-${BRANCH_PY[p[1]]} ${STEMS[p[0]]}${BRANCHES[p[1]]}`;

  function todayInfo(y, m, d, hh, mi, tz) {
    const r = pillars(y, m, d, hh, mi, tz);
    const pad2 = (n) => String(n).padStart(2, "0");
    const dateIso = `${y}-${pad2(m)}-${pad2(d)}`;
    const dateEn = `${MONTHS_SHORT_EN[m - 1]} ${d}, ${y}`;
    const clock = hh != null ? `${pad2(hh)}:${pad2(mi || 0)}` : "12:00";
    const ps = [r.year, r.month, r.day, r.hour].filter(Boolean);
    return {
      r,
      dateIso,
      dateEn,
      clock,
      zhFour: ps.map(name).join(" "),
      enThree: [r.year, r.month, r.day].map(pillarEn).join(" · "),
      enFour: ps.map(pillarEn).join(" · "),
      termZh: MONTH_START[r.mIdx],
      termEn: MONTH_START_EN[r.mIdx],
    };
  }

  const api = { STEMS, BRANCHES, jdn, sunLongitude, pillars, name, todayInfo };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return; }
  root.WPBazi = api;

  /* ------------------------------------------------------------------ UI */
  const EN = () => (document.documentElement.lang || "").startsWith("en");
  const T = (zh, en) => (EN() ? en : zh);
  const GODS_ZH = [["比肩", "劫财"], ["食神", "伤官"], ["偏财", "正财"], ["七杀", "正官"], ["偏印", "正印"]];
  const GODS_EN = [["Bijian 比肩", "Jiecai 劫财"], ["Shishen 食神", "Shangguan 伤官"], ["Piancai 偏财", "Zhengcai 正财"], ["Qisha 七杀", "Zhengguan 正官"], ["Pianyin 偏印", "Zhengyin 正印"]];
  const PH = () => (EN() ? ["Mu 木", "Huo 火", "Tu 土", "Jin 金", "Shui 水"] : "木火土金水".split(""));
  const PH_EMOJI = ["🌿", "🔥", "⛰️", "⚙️", "💧"];
  const h = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const god = (ds, s) => (EN() ? GODS_EN : GODS_ZH)[mod(Math.floor(s / 2) - Math.floor(ds / 2), 5)][s % 2 !== ds % 2 ? 1 : 0];
  const colPair = (p) => `<b class="wx${Math.floor(p[0] / 2)}">${STEMS[p[0]]}</b><b class="wx${ZH_WX[p[1]]}">${BRANCHES[p[1]]}</b>`;
  const colPairEn = (p) => `${STEM_PY[p[0]]}-${BRANCH_PY[p[1]]} ${colPair(p)}`;

  function renderTodayWidgets(base) {
    const els = document.querySelectorAll("[data-wp-today]");
    if (!els.length) return;
    const now = new Date();
    const info = todayInfo(now.getFullYear(), now.getMonth() + 1, now.getDate(), now.getHours(), now.getMinutes(), -now.getTimezoneOffset() / 60);
    const r = info.r;
    const en = EN();
    const href = (en ? base + "en/" : base) + "play/?today=1#lv-me";
    const title = en
      ? `Local time ${info.dateEn} ${info.clock} (past ${info.termEn}) · Four pillars: ${info.enFour} · Click to see derivation`
      : `当前本地时间 ${info.dateIso} ${info.clock}（已过${info.termZh}）· 四柱：${info.zhFour} · 点击查看推导`;
    const heroHtml = en
      ? `<span class="wp-th-top"><i class="wp-pulse-dot" aria-hidden="true"></i><span>TODAY · ${info.dateEn.toUpperCase()}</span> <span class="wp-th-clock">${info.clock}</span></span>` +
        `<span class="wp-th-gz">${colPairEn(r.year)} · ${colPairEn(r.day)} day</span>`
      : `<span class="wp-th-top"><i class="wp-pulse-dot" aria-hidden="true"></i><span>今日 ${info.dateIso}</span> <span class="wp-th-clock">${info.clock}</span></span>` +
        `<span class="wp-th-gz">${colPair(r.year)}年 ${colPair(r.month)}月 ${colPair(r.day)}日 ${colPair(r.hour)}时</span>`;
    const headHtml = en
      ? `<i class="wp-pulse-dot" aria-hidden="true"></i><span class="wp-td-date">${info.dateEn}</span> <span class="wp-td-sep">·</span> <span class="wp-td-gz">${colPairEn(r.day)} day</span>`
      : `<i class="wp-pulse-dot" aria-hidden="true"></i><span class="wp-td-date">${info.dateIso}</span> <span class="wp-td-sep">·</span> <span class="wp-td-gz">${colPair(r.year)} ${colPair(r.month)} ${colPair(r.day)} ${colPair(r.hour)}</span>`;
    els.forEach((el) => {
      const mode = el.getAttribute("data-wp-today");
      el.href = href;
      el.title = title;
      el.innerHTML = mode === "hero" ? heroHtml : headHtml;
      el.hidden = false;
    });
  }

  let chartsP = null;
  function charts(base) {
    if (!chartsP) chartsP = fetch(base + "assets/charts.json").then((r) => (r.ok ? r.json() : [])).catch(() => []);
    return chartsP;
  }

  function mount(el, base) {
    if (el.dataset.ready) return;
    el.dataset.ready = "1";
    const off = -new Date().getTimezoneOffset() / 60;
    const tzs = [];
    for (let t = -12; t <= 14; t += 0.5) if (Number.isInteger(t) || [3.5, 4.5, 5.5, 5.75, 6.5, 9.5].includes(t)) tzs.push(t);
    if (!tzs.includes(off)) tzs.push(off);
    tzs.sort((a, b) => a - b);
    const tzLabel = (t) => "UTC" + (t >= 0 ? "+" : "−") + Math.abs(t) + (t === 8 ? T("（北京时间）", " (China)") : "");
    const form = h("form", "wp-bz-form",
      `<label>${T("出生日期", "Date of birth")}<input type="date" name="d" min="1700-01-01" max="2100-12-31" required></label>` +
      `<label>${T("出生时间", "Time of birth")}<input type="time" name="t"></label>` +
      `<label>${T("出生地时区", "Time zone at birth")}<select name="z">${tzs.map((t) => `<option value="${t}"${t === off ? " selected" : ""}>${tzLabel(t)}</option>`).join("")}</select></label>` +
      `<button type="submit" class="wp-cta">${T("换算成八个字", "Convert to eight characters")}</button>` +
      `<span class="wp-bz-demos">${T("或者试试：", "Or try: ")}` +
      `<button type="button" class="wp-bz-demo" data-today="1">${T("此刻（今日干支）", "Right now (today's pillars)")}</button>` +
      `<button type="button" class="wp-bz-demo" data-d="1773-06-07" data-t="08:00" data-z="8">${T("任铁樵（他把自己的八字写进了书里）", "Ren Tieqiao, who put his own chart in his book")}</button>` +
      `<button type="button" class="wp-bz-demo" data-d="1912-06-23" data-t="" data-z="0">${T("图灵（1912-06-23，伦敦）", "Alan Turing (23 June 1912, London)")}</button></span>`);
    const out = h("div", "wp-bz-out");
    el.append(form, h("p", "wp-bz-priv", T("🔒 只在你的浏览器里计算，不会上传，也不保存。时间不填就只算前三柱。",
      "🔒 Computed in your browser only. Nothing is uploaded or stored. Leave the time empty to get the first three pillars.")), out);
    function fillToday() {
      const now = new Date();
      const pad2 = (n) => String(n).padStart(2, "0");
      form.d.value = `${now.getFullYear()}-${pad2(now.getMonth() + 1)}-${pad2(now.getDate())}`;
      form.t.value = `${pad2(now.getHours())}:${pad2(now.getMinutes())}`;
      form.z.value = String(-now.getTimezoneOffset() / 60);
      run();
    }
    form.querySelectorAll(".wp-bz-demo").forEach((btn) => {
      btn.onclick = () => {
        if (btn.dataset.today) { fillToday(); return; }
        form.d.value = btn.dataset.d; form.t.value = btn.dataset.t; form.z.value = btn.dataset.z; run();
      };
    });
    form.onsubmit = (e) => { e.preventDefault(); run(); };

    function run() {
      if (!form.d.value) return;
      const [y, m, d] = form.d.value.split("-").map(Number);
      const tm = form.t.value ? form.t.value.split(":").map(Number) : null;
      const tz = parseFloat(form.z.value);
      const r = pillars(y, m, d, tm ? tm[0] : null, tm ? tm[1] : 0, tz);
      render(r, { y, m, d, tm, tz });
    }

    if (typeof URLSearchParams !== "undefined" && new URLSearchParams(root.location ? root.location.search : "").get("today") === "1") {
      fillToday();
    }

    function render(r, inp) {
      const ds = r.day[0];
      const cols = [["year", T("年", "Year")], ["month", T("月", "Month")], ["day", T("日", "Day")], ["hour", T("时", "Hour")]].map(([k, lab]) => {
        const p = r[k];
        if (!p) return `<div class="ml-col wp-bz-na"><small>${lab}</small><b>?</b><b>?</b><em>${T("未填", "not given")}</em></div>`;
        return `<div class="ml-col${k === "day" ? " ml-day" : ""}"><small>${lab}</small><b class="wx${Math.floor(p[0] / 2)}">${STEMS[p[0]]}</b>` +
          `<b class="wx${ZH_WX[p[1]]}">${BRANCHES[p[1]]}</b><em>${k === "day" ? T("日主", "Day stem") : god(ds, p[0])}</em></div>`;
      }).join("");
      const eight = [r.year, r.month, r.day, r.hour].filter(Boolean);
      const tally = [0, 0, 0, 0, 0];
      eight.forEach((p) => { tally[Math.floor(p[0] / 2)]++; tally[ZH_WX[p[1]]]++; });
      const bars = tally.map((n, k) => `<span class="wx${k}"><i>${PH_EMOJI[k]}</i>${PH()[k]} <b>${n}</b></span>`).join("");
      const yStem = STEMS[r.year[0]], term = (EN() ? MONTH_START_EN : MONTH_START)[r.mIdx], termDeg = mod(315 + 30 * r.mIdx, 360);
      const firstMonthIdx = mod((r.year[0] % 5) * 2 + 2, 10);
      const firstMonth = STEMS[firstMonthIdx] + "寅";
      const firstMonthEn = `${STEM_PY[firstMonthIdx]}-Yin ${firstMonth}`;
      const steps = [
        [T("年柱", "Year"), EN() ? pillarEn(r.year) : name(r.year), T(
          `年在立春换，不在元旦。这一天算 ${r.solarYear} 年：(${r.solarYear} − 4) mod 10 = ${r.year[0]} → ${yStem}，mod 12 = ${r.year[1]} → ${BRANCHES[r.year[1]]}。`,
          `The year turns at Start of Spring (about 4 February), not on 1 January. This date counts as ${r.solarYear}: (${r.solarYear} − 4) mod 10 = ${r.year[0]} → ${stemEn(r.year[0])}; mod 12 = ${r.year[1]} → ${branchEn(r.year[1])}.`)],
        [T("月柱", "Month"), EN() ? pillarEn(r.month) : name(r.month), T(
          `月按节气换。此刻太阳黄经约 ${r.lon.toFixed(2)}°，已过${term}（${termDeg}°），是${BRANCHES[r.month[1]]}月。${yStem}年的正月是${firstMonth}，往后数 ${r.mIdx} 个月 → ${name(r.month)}。`,
          `Months turn at twelve fixed points of the sun's path. The sun's longitude was about ${r.lon.toFixed(2)}°, past ${term} (${termDeg}°), which makes it the ${branchEn(r.month[1])} month. In a ${stemEn(r.year[0])} year the first month is ${firstMonthEn}; counting forward ${r.mIdx} month(s) gives ${pillarEn(r.month)}.`)],
        [T("日柱", "Day"), EN() ? pillarEn(r.day) : name(r.day), T(
          `日子只是六十一轮往下数，和年月无关。儒略日数 ${r.dayJdn}，(${r.dayJdn} + 49) mod 60 = ${r.dIdx} → ${name(r.day)}。${r.late ? "23 点以后按次日算。" : ""}`,
          `Days are counted straight through the cycle of sixty, independently of year and month. Julian day number ${r.dayJdn}; (${r.dayJdn} + 49) mod 60 = ${r.dIdx} → ${pillarEn(r.day)}.${r.late ? " From 23:00 onward the date counts as the next day." : ""}`)],
      ];
      if (r.hour) {
        const firstHourIdx = mod((ds % 5) * 2, 10);
        steps.push([T("时柱", "Hour"), EN() ? pillarEn(r.hour) : name(r.hour), T(
          `每两小时一个时辰，${String(inp.tm[0]).padStart(2, "0")}:${String(inp.tm[1]).padStart(2, "0")} 属${BRANCHES[r.hour[1]]}时。${STEMS[ds]}日的子时是${STEMS[firstHourIdx]}子，数到${BRANCHES[r.hour[1]]} → ${name(r.hour)}。`,
          `The day has twelve two-hour periods; ${String(inp.tm[0]).padStart(2, "0")}:${String(inp.tm[1]).padStart(2, "0")} falls in the ${branchEn(r.hour[1])} hour. On a ${stemEn(ds)} day the first (Zi 子) hour is ${STEM_PY[firstHourIdx]}-Zi ${STEMS[firstHourIdx]}子; counting forward to ${branchEn(r.hour[1])} gives ${pillarEn(r.hour)}.`)]);
      }
      const warn = r.toTerm < 0.03 ? `<p class="wp-bz-warn">⚠ ${T(
        "这个时刻离交节不到半小时。本页的太阳位置公式误差约 15 分钟，月柱（立春前后还包括年柱）可能差一位，请以专业历表为准。",
        "This moment is within about half an hour of a month boundary. The solar-position formula used here is accurate to about 15 minutes, so the month pillar (and, around the Start of Spring, the year pillar) may be off by one.")}</p>` : "";
      out.innerHTML =
        `<div class="wp-bz-chart"><div class="ml-grid">${cols}</div><div class="wp-bz-tally">${bars}</div></div>${warn}` +
        `<div class="wp-bz-steps">${steps.map(([a, b, c]) => `<div><span>${a}</span><b>${b}</b><p>${c}</p></div>`).join("")}</div>` +
        `<div class="wp-bz-cell"></div>` +
        `<p class="wp-limit"><b>${T("边界", "Scope note")}</b>　${T(
          "到这里为止全是历法换算，结果是确定的，换谁来算都一样。这八个字「说明」什么，是各家书里的解读，本站只整理这些解读，不做预测。按钟表时间计算，未做真太阳时校正。",
          "Everything up to this point is calendar arithmetic. The result is deterministic: anyone who does the calculation gets the same eight characters. What those characters are taken to mean is a matter of interpretation in the books; this site documents those readings and makes no predictions. The calculation uses clock time, with no correction to true solar time.")}</p>`;
      charts(base).then((list) => {
        const cell = out.querySelector(".wp-bz-cell");
        if (!cell || !list.length) return;
        const pre = EN() ? base + "en/" : base;
        const same = list.filter((c) => c.d === r.day[0] && c.m === r.month[1]).sort((x, y) => (y.r ? 1 : 0) - (x.r ? 1 : 0));   // reviewed charts first
        const exact = r.hour ? list.filter((c) => c.p === [r.year, r.month, r.day, r.hour].map(name).join(" ")) : [];
        const item = (c) => `<li><a href="${pre}${c.u}"><code>${c.id}</code></a> <span>${c.p}</span>` + (c.r ? ` <a class="rv" href="${pre}${c.r}">${T("复盘", "review")} →</a>` : "") + `</li>`;
        const head = T(
          `书里按「日干 × 月支」把命例分成 120 格。你在 <b>${STEMS[ds]}日 · ${BRANCHES[r.month[1]]}月</b> 这一格，本站收录的命例里有 <b>${same.length}</b> 个同格：`,
          `Charts can be sorted into 120 cells by day stem × month branch. Yours is the <b>${stemEn(ds)} day · ${branchEn(r.month[1])} month</b> cell; <b>${same.length}</b> of the charts transcribed on this site fall in the same cell:`);
        cell.innerHTML = `<h3>${T("📚 书里和你同一格的命例", "📚 Charts in the books that fall in the same cell")}</h3><p>${head}</p>` +
          (exact.length ? `<p class="wp-bz-exact">${T("其中四柱完全相同的：", "With exactly the same four pillars: ")}${exact.map((c) => `<a href="${pre}${c.u}"><code>${c.id}</code></a>`).join(" ")}</p>` : "") +
          (same.length ? `<ul class="wp-bz-list">${same.slice(0, 12).map(item).join("")}</ul>` : "") +
          (same.length > 12 ? `<p><a href="${pre}charts/">${T(`还有 ${same.length - 12} 个，见命例索引 →`, `${same.length - 12} more in the chart index →`)}</a></p>` : "") +
          `<p class="wp-bz-note">${T("同格只表示日干和出生月份相同，书里对这些命例的判断各不相同。", "Falling in the same cell means only that the day stem and birth month are the same. The books reach very different verdicts on these charts.")}</p>`;
      });
      out.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  const esc = (s) => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const deckPills = (ps) => '<div class="wp-nc-pl">' + ps.map(([s, b], i) =>
    `<span class="pl${i === 2 ? " day" : ""}"><b class="wx${Math.floor(s / 2)}">${STEMS[s]}</b><b class="wx${ZH_WX[b]}">${BRANCHES[b]}</b></span>`
  ).join("") + '</div>';
  const deckCache = new Map();
  function loadDeck(url) {
    if (!deckCache.has(url)) {
      deckCache.set(url, fetch(url).then((r) => (r.ok ? r.json() : [])).catch(() => []));
    }
    return deckCache.get(url);
  }

  function mountDailyStrip(strip, base) {
    if (strip.dataset.ready) return;
    strip.dataset.ready = "1";
    const deckUrl = strip.getAttribute("data-deck");
    const slot = strip.querySelector("[data-daily-card]");
    const lbl = strip.querySelector("[data-daily-lbl]");
    const shufBtn = strip.querySelector("[data-daily-shuffle]");
    const resetBtn = strip.querySelector("[data-daily-reset]");
    if (!deckUrl || !slot || !shufBtn) return;

    const en = EN();
    const pre = en ? base + "en/" : base;
    let currentId = "";
    let order = [];
    let seen = 0;

    function refill(deck, excludeId) {
      order = deck.map((_, i) => i);
      for (let i = order.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [order[i], order[j]] = [order[j], order[i]];
      }
      if (excludeId && order.length > 1 && deck[order[0]].id === excludeId) {
        [order[0], order[1]] = [order[1], order[0]];
      }
    }

    function renderCard(item, animate) {
      currentId = item.id;
      const quote = item.quote
        ? `<div class="wp-nc-q"><span>${en ? "Book · " : "原批 · "}</span>${en ? esc(item.quote) : `「${esc(item.quote)}」`}</div>`
        : "";
      const pt = item.pt ? `<div class="wp-nc-pt">${esc(item.pt)}</div>` : "";
      slot.innerHTML =
        `<a class="wp-note-card${animate ? " wp-card-flash" : ""}" href="${esc(pre + item.href)}">` +
        `<div class="wp-nc-top"><span class="anno-badge">${en ? "✍️ My note" : "✍️ 我的批注"}</span><code>${esc(item.id)}</code>${deckPills(item.pillars)}</div>` +
        `<div class="wp-nc-who">${esc(item.who)}</div>${quote}${pt}` +
        `<div class="wp-nc-body">${esc(item.body)}</div>` +
        `<div class="wp-nc-foot"><span>${esc(item.foot)}</span><b>${en ? "Read review →" : "读复盘 →"}</b></div>` +
        `</a>`;
    }

    function showDaily(deck, animate) {
      if (!deck.length) return;
      const now = new Date();
      const r = pillars(now.getFullYear(), now.getMonth() + 1, now.getDate(), now.getHours(), now.getMinutes(), -now.getTimezoneOffset() / 60);
      const ds = r.day[0];
      const pool = deck.filter((x) => x.day === ds);
      const list = pool.length ? pool : deck;
      const pick = list[mod(r.dayJdn, list.length)];
      renderCard(pick, animate);
      if (lbl) {
        const phaseZh = "木火土金水"[Math.floor(ds / 2)];
        lbl.textContent = en
          ? `Today's Case · ${pillarEn(r.day)} day (${pool.length} ${stemEn(ds)} cases)`
          : `今日同日主复盘 · ${name(r.day)}日（${STEMS[ds]}${phaseZh}日主 · 共 ${pool.length} 例）`;
      }
      if (resetBtn) resetBtn.hidden = true;
    }

    loadDeck(deckUrl).then((deck) => {
      if (!deck || !deck.length) return;
      showDaily(deck, false);

      shufBtn.onclick = () => {
        const ico = shufBtn.querySelector(".wp-shuf-ico");
        if (ico) {
          ico.classList.remove("is-spin");
          void ico.offsetWidth;
          ico.classList.add("is-spin");
        }
        if (!order.length) refill(deck, currentId);
        const item = deck[order.shift()];
        seen = (seen % deck.length) + 1;
        renderCard(item, true);
        if (lbl) {
          lbl.textContent = en
            ? `Random Review · ${seen} / ${deck.length}`
            : `随机选读 · 第 ${seen} / ${deck.length} 篇复盘`;
        }
        if (resetBtn) resetBtn.hidden = false;
      };

      if (resetBtn) {
        resetBtn.onclick = () => {
          seen = 0;
          showDaily(deck, true);
        };
      }
    });
  }

  const SRC = (document.currentScript && document.currentScript.src) || "";
  const BASE = SRC.replace(/assets\/js\/bazi\.js.*$/, "");
  let ticker = null;
  function init(body) {
    renderTodayWidgets(BASE);
    if (!ticker && typeof setInterval === "function") {
      ticker = setInterval(() => renderTodayWidgets(BASE), 30000);
    }
    body.querySelectorAll("[data-daily-strip]").forEach((el) => mountDailyStrip(el, BASE));
    body.querySelectorAll("[data-bazi]").forEach((el) => mount(el, BASE));
  }
  if (root.document$) root.document$.subscribe(({ body }) => init(body));
  else document.addEventListener("DOMContentLoaded", () => init(document.body));
})(typeof window !== "undefined" ? window : globalThis);
