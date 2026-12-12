/* 命例复盘卡片墙：搜索、按原批所载的事实标签 / 日主筛选、按章节分组、紧凑显示。
   卡片本身由 hooks/cards.py 在构建时写进页面；没有脚本时就是按章节排的全部卡片。 */
(function () {
  function setup(el) {
    if (el.dataset.ready) return; el.dataset.ready = "1";
    const grid = el.querySelector(".fc-grid"), bar = el.querySelector(".fc-bar"), empty = el.querySelector(".fc-empty");
    const cards = [...grid.querySelectorAll(".fc-card")];
    const search = bar.querySelector("input"), count = bar.querySelector(".fc-count");
    const st = { tag: "", ph: "", q: "" };
    cards.forEach((c, i) => { c._i = i; c._q = c.dataset.q.toLowerCase(); c._t = (c.dataset.tags || "").split("|"); });
    bar.hidden = false;
    function head(title, sub) {
      const d = document.createElement("div"); d.className = "fc-gh";
      const b = document.createElement("b"), s = document.createElement("span");
      b.textContent = title; s.textContent = sub; d.append(b, s); return d;
    }
    function render() {
      const words = st.q.toLowerCase().split(/\s+/).filter(Boolean);
      const hit = cards.filter((c) => (!st.tag || c._t.includes(st.tag)) && (!st.ph || c.dataset.ph === st.ph) && words.every((w) => c._q.includes(w)));
      const key = (c) => c.dataset.ch, order = (c) => +c.dataset.ch;
      const groups = new Map();
      [...hit].sort((a, b) => order(a) - order(b) || a._i - b._i).forEach((c) => { const k = key(c); if (!groups.has(k)) groups.set(k, []); groups.get(k).push(c); });
      const frag = document.createDocumentFragment();
      groups.forEach((list, k) => {
        frag.append(head(list[0].dataset.chn, "第 " + k + " 篇 · " + list.length + " 例"));
        list.forEach((c) => frag.append(c));
      });
      grid.replaceChildren(frag);
      empty.hidden = hit.length > 0;
      count.textContent = hit.length === cards.length ? "共 " + cards.length + " 例" : hit.length + " / " + cards.length + " 例";
    }
    bar.querySelectorAll(".fc-chip").forEach((b) => b.addEventListener("click", () => {
      const k = b.dataset.k; st[k] = st[k] === b.dataset.v ? "" : b.dataset.v;
      bar.querySelectorAll('.fc-chip[data-k="' + k + '"]').forEach((x) => { const on = x.dataset.v === st[k]; x.classList.toggle("on", on); x.setAttribute("aria-pressed", on); });
      render();
    }));
    bar.querySelectorAll(".fc-seg").forEach((seg) => seg.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
      seg.querySelectorAll("button").forEach((x) => x.classList.toggle("on", x === b));
      el.classList.toggle("dense", !!b.dataset.v);
    })));
    search.addEventListener("input", () => { st.q = search.value; render(); });
    render();
  }
  function setupNotes(el) {
    if (el.dataset.ready) return; el.dataset.ready = "1";
    const bar = el.querySelector(".wp-notes-bar"), grid = el.querySelector(".wp-notes-grid"), empty = el.querySelector(".wp-notes-empty");
    if (!bar || !grid) return;
    const cards = [...grid.querySelectorAll(".wp-note-card")];
    const search = bar.querySelector("input"), sel = bar.querySelector(".wp-notes-sel"), count = bar.querySelector(".wp-notes-count");
    const st = { wx: "", kind: "", ch: "", q: "" };
    cards.forEach((c) => { c._q = (c.dataset.q || "").toLowerCase(); });
    bar.hidden = false;
    function render() {
      const words = st.q.toLowerCase().split(/\s+/).filter(Boolean);
      let shown = 0;
      cards.forEach((c) => {
        const ok = (!st.wx || c.dataset.wx === st.wx)
          && (!st.kind || c.dataset.kind === st.kind)
          && (!st.ch || c.dataset.ch === st.ch)
          && words.every((w) => c._q.includes(w));
        c.hidden = !ok;
        if (ok) shown += 1;
      });
      if (empty) empty.hidden = shown > 0;
      if (count) {
        const allTpl = count.dataset.tplAll || "{n}", hitTpl = count.dataset.tplHit || "{k} / {n}";
        count.textContent = (shown === cards.length ? allTpl : hitTpl).replace("{k}", String(shown)).replace("{n}", String(cards.length));
      }
    }
    bar.querySelectorAll(".fc-chip[data-nk]").forEach((b) => b.addEventListener("click", () => {
      const k = b.dataset.nk; st[k] = st[k] === b.dataset.v ? "" : b.dataset.v;
      bar.querySelectorAll('.fc-chip[data-nk="' + k + '"]').forEach((x) => {
        const on = x.dataset.v === st[k]; x.classList.toggle("on", on); x.setAttribute("aria-pressed", String(on));
      });
      render();
    }));
    if (sel) sel.addEventListener("change", () => { st.ch = sel.value; render(); });
    if (search) search.addEventListener("input", () => { st.q = search.value; render(); });
    render();
  }
  function init() {
    document.querySelectorAll("[data-cards]").forEach(setup);
    document.querySelectorAll("[data-notes-wall]").forEach(setupNotes);
  }
  if (window.document$) window.document$.subscribe(init); else document.addEventListener("DOMContentLoaded", init);
})();
