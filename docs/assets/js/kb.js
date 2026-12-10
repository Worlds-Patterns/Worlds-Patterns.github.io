/* 结构化知识（试做）：逐例浏览推理图。数据在 assets/data/kb-graphs.json（hooks/kb.py 生成）。 */
(function () {
  const KIND = { structural: ["盘面", "f"], strength: ["旺衰", "j"], mechanism: ["机制", "j"], yongshen: ["取用", "j"], luck: ["行运", "e"], outcome: ["生平", "e"], doctrine: ["论说", "d"], symbolic: ["取象", "d"], conclusion: ["断语", "d"] };
  const RES = { satisfied: "盘面相符", conflicting: "两说", not_satisfied: "与盘面不符", unknown: "无法判定" };
  const FORM = { yes: "可写成判定", partial: "部分可写", no: "写不成判定" };
  const GAN = "甲乙丙丁戊己庚辛壬癸", ZHI = "子丑寅卯辰巳午未申酉戌亥", ZWX = [4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4];
  const SRC = (document.currentScript && document.currentScript.src) || "";
  const BASE = SRC.replace(/assets\/js\/kb\.js.*$/, "");
  let data = null;
  const h = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  function pillars(pl) {
    const box = h("div", "fc-pillars");
    pl.forEach((p, i) => { const d = h("div", "fc-pl" + (i === 2 ? " day" : "")); d.append(h("b", "wx" + (GAN.indexOf(p[0]) >> 1), p[0]), h("b", "wx" + ZWX[ZHI.indexOf(p[1])], p[1])); box.append(d); });
    return box;
  }
  function step(o, layer, rules) {
    const li = h("li", "kb-step kb-" + layer); li.id = "kb-" + o.id;
    const head = h("div", "kb-sh");
    head.append(h("code", null, o.id));
    if (o.k && KIND[o.k]) head.append(h("span", "kb-kind kb-" + KIND[o.k][1], KIND[o.k][0]));
    if (o.a) head.append(h("span", "kb-kind kb-m", o.a));
    if (o.src) head.append(h("span", "kb-src", o.src));
    if (o.m) { const b = h("span", "kb-res kb-" + o.m.result, RES[o.m.result]); if (o.m.why) b.title = o.m.why; head.append(b); }
    li.append(head, h("p", "kb-claim", o.c), h("p", "kb-quote", "「" + o.q + "」"));
    const foot = h("div", "kb-sf");
    const refs = o.p && o.p.length ? ["依据", o.p] : o.s && o.s.length ? [layer === "b" ? "补的是" : "说的是", o.s] : null;
    if (refs) { foot.append(h("span", null, refs[0])); refs[1].forEach((id) => { const a = h("a", null, id); a.href = "#kb-" + id; a.addEventListener("click", (e) => { e.preventDefault(); const t = document.getElementById("kb-" + id); if (t) { t.scrollIntoView({ block: "center", behavior: "smooth" }); t.classList.add("hit"); setTimeout(() => t.classList.remove("hit"), 1200); } }); foot.append(a); }); }
    if (o.r && rules[o.r]) foot.append(h("span", "kb-rule", "规则：" + rules[o.r].s));
    if (o.m && o.m.why) foot.append(h("span", "kb-why", "程序：" + o.m.why));
    if (foot.childNodes.length) li.append(foot);
    return li;
  }
  function section(title, sub, layer) { const s = h("section", "kb-sec kb-l" + layer); const hd = h("h3", null, title); if (sub) hd.append(h("small", null, sub)); s.append(hd); return s; }
  function render(el, c) {
    const out = el.querySelector(".kb-out"); out.replaceChildren();
    const top = h("div", "kb-top"); const t = h("div");
    const a = h("a", null, "读这一例的复盘 →"); a.href = BASE + "ditiansui/fupan/" + c.slug + "/";
    t.append(h("small", null, c.id + " · " + c.ch), h("b", null, c.who + (c.ht ? "　" + c.ht : "")), a);
    top.append(t, pillars(c.pl)); out.append(top);
    const rules = {}; c.R.forEach((r) => (rules[r.key] = r));
    let s = section("原批的推理", "任铁樵原文，按原文顺序 · " + c.A.length + " 步", "a"); let ul = h("ol", "kb-steps"); c.A.forEach((o) => ul.append(step(o, "a", rules))); s.append(ul); out.append(s);
    if (c.R.length) { s = section("用到的规则", "脱离本例的一般说法 · " + c.R.length + " 条", "r"); ul = h("ul", "kb-rules"); c.R.forEach((r) => { const li = h("li"); li.append(h("b", null, r.s)); const m = h("div", "kb-sf"); m.append(h("span", "kb-kind kb-" + (r.e ? "f" : "d"), r.e ? "原批明说" : "由例归纳"), h("span", "kb-src", FORM[r.f] || "")); if (r.e && r.q) m.append(h("span", "kb-quote", "「" + r.q + "」")); if (r.p) m.append(h("span", "kb-why", "还缺：" + r.p)); li.append(m); ul.append(li); }); s.append(ul); out.append(s); }
    if (c.B.length) { s = section("复盘补出的", "原批没有明写、复盘补上的步骤 · " + c.B.length + " 条", "b"); ul = h("ul", "kb-steps"); c.B.forEach((o) => ul.append(step(o, "b", rules))); s.append(ul); out.append(s); }
    if (c.M.length) { s = section("现代类比", "复盘里的比方，帮助理解，不参与推理 · " + c.M.length + " 条", "m"); ul = h("ul", "kb-steps"); c.M.forEach((o) => ul.append(step(o, "m", rules))); s.append(ul); out.append(s); }
    s = section("用神：原批与复盘", "", "y"); const y = h("div", "kb-ys");
    [["原批", c.Y.a, c.Y.a && c.Y.a.stated === false], ["复盘", c.Y.r, false]].forEach(([name, v, none]) => { const d = h("div"); d.append(h("small", null, name)); if (!v || none) d.append(h("p", null, "没有明说用神")); else { d.append(h("p", null, (v.use && v.use.length ? "用 " + v.use.join("、") : "") + (v.avoid && v.avoid.length ? "　忌 " + v.avoid.join("、") : "") || "—")); if (v.quote) d.append(h("p", "kb-quote", "「" + v.quote + "」")); } y.append(d); });
    s.append(y);
    if (c.D.length) { ul = h("ul", "kb-notes"); c.D.forEach((d) => { const li = h("li"); li.append(h("span", "kb-kind kb-d", d.type), document.createTextNode(d.point)); ul.append(li); }); s.append(ul); }
    if (c.Q.length) { ul = h("ul", "kb-notes"); c.Q.forEach((q) => { const li = h("li"); li.append(h("span", "kb-kind kb-e", "疑点"), document.createTextNode(q)); ul.append(li); }); s.append(ul); }
    out.append(s);
  }
  function setup(el) {
    if (el.dataset.ready) return; el.dataset.ready = "1";
    const sel = el.querySelector("select");
    const show = (id, push) => { const c = data.find((x) => x.id === id) || data[0]; sel.value = c.id; render(el, c); if (push) history.replaceState(null, "", "#" + encodeURIComponent(c.id)); };
    const start = () => show(decodeURIComponent(location.hash.slice(1)) || data[0].id);
    sel.addEventListener("change", () => show(sel.value, true));
    el.querySelectorAll("[data-go]").forEach((b) => b.addEventListener("click", () => { const i = data.findIndex((x) => x.id === sel.value); show(data[(i + +b.dataset.go + data.length) % data.length].id, true); }));
    if (data) return start();
    el.querySelector(".kb-wait").textContent = "正在读取…";
    fetch(BASE + "assets/data/kb-graphs.json").then((r) => r.json()).then((d) => { data = d; start(); }).catch(() => { el.querySelector(".kb-wait").textContent = "数据没有读到，请刷新重试。"; });
  }
  function init() { document.querySelectorAll("[data-kb]").forEach(setup); }
  if (window.document$) window.document$.subscribe(init); else document.addEventListener("DOMContentLoaded", init);
})();
