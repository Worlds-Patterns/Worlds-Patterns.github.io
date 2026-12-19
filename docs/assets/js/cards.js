/* 命例复盘卡片墙 + 我的批注筛选 + 名人命盘筛选 + 613 造总索引折叠搜索。 */
(function () {
  function setup(el) {
    if (el.dataset.ready) return; el.dataset.ready = "1";
    const isEn = el.dataset.lang === "en" || (document.documentElement.lang || "").toLowerCase().startsWith("en");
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
        const subLbl = isEn
          ? ("Ch. " + Number(k) + " · " + list.length + (list.length === 1 ? " case" : " cases"))
          : ("第 " + k + " 篇 · " + list.length + " 例");
        frag.append(head(list[0].dataset.chn, subLbl));
        list.forEach((c) => frag.append(c));
      });
      grid.replaceChildren(frag);
      empty.hidden = hit.length > 0;
      count.textContent = isEn
        ? (hit.length === cards.length ? cards.length + " cases" : hit.length + " / " + cards.length + " cases")
        : (hit.length === cards.length ? "共 " + cards.length + " 例" : hit.length + " / " + cards.length + " 例");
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

  function setupMingren(el) {
    if (el.dataset.ready) return; el.dataset.ready = "1";
    const bar = el.querySelector(".mr-bar"), empty = el.querySelector(".mr-empty");
    const secs = [...el.querySelectorAll("[data-mr-sec]")];
    const cards = [...el.querySelectorAll(".mr-card")];
    if (!bar || !cards.length) return;
    const search = bar.querySelector("input"), count = bar.querySelector(".mr-count");
    const st = { mode: "", q: "" };
    cards.forEach((c) => { c._q = (c.dataset.q || "").toLowerCase(); });
    bar.hidden = false;
    function render() {
      const words = st.q.toLowerCase().split(/\s+/).filter(Boolean);
      let shown = 0;
      secs.forEach((sec) => {
        let secHit = 0;
        sec.querySelectorAll(".mr-card").forEach((c) => {
          const ok = (!st.mode
            || (st.mode === "four" && c.dataset.four === "1")
            || (st.mode === "three" && c.dataset.four === "0")
            || (st.mode === "noted" && c.dataset.noted === "1"))
            && words.every((w) => c._q.includes(w));
          c.hidden = !ok;
          if (ok) { secHit += 1; shown += 1; }
        });
        sec.hidden = secHit === 0;
      });
      if (empty) empty.hidden = shown > 0;
      if (count) {
        const allTpl = count.dataset.tplAll || "{n}", hitTpl = count.dataset.tplHit || "{k} / {n}";
        count.textContent = (shown === cards.length ? allTpl : hitTpl).replace("{k}", String(shown)).replace("{n}", String(cards.length));
      }
    }
    bar.querySelectorAll(".fc-chip[data-mk]").forEach((b) => b.addEventListener("click", () => {
      const v = b.dataset.v || "";
      st.mode = st.mode === v ? "" : v;
      bar.querySelectorAll(".fc-chip[data-mk]").forEach((x) => {
        const on = (x.dataset.v || "") === st.mode;
        x.classList.toggle("on", on); x.setAttribute("aria-pressed", String(on));
      });
      render();
    }));
    if (search) search.addEventListener("input", () => { st.q = search.value; render(); });
    render();
  }

  function setupChartsHub(root) {
    const cellsFold = root.querySelector("[data-charts-cells]");
    if (cellsFold && !cellsFold.dataset.ready) {
      cellsFold.dataset.ready = "1";
      const openHash = (id) => {
        const target = id && document.getElementById(id);
        if (!target || !cellsFold.contains(target)) return;
        cellsFold.open = true;
        requestAnimationFrame(() => target.scrollIntoView({ behavior: "smooth", block: "center" }));
      };
      root.querySelectorAll('.ml-index td.on a[href^="#g-"]').forEach((a) => {
        a.addEventListener("click", (e) => {
          e.preventDefault();
          const id = a.getAttribute("href").slice(1);
          history.replaceState(null, "", "#" + id);
          openHash(id);
        });
      });
      if (location.hash && location.hash.startsWith("#g-")) openHash(location.hash.slice(1));
    }

    root.querySelectorAll("[data-charts-all-box]").forEach((box) => {
      if (box.dataset.ready) return; box.dataset.ready = "1";
      const bar = box.querySelector(".wp-charts-bar"), fold = box.querySelector("[data-charts-all]");
      const rows = [...box.querySelectorAll("tbody tr")], empty = box.querySelector(".wp-charts-empty");
      if (!bar || !fold || !rows.length) return;
      const search = bar.querySelector("input"), count = bar.querySelector(".wp-charts-count");
      const st = { filter: "", q: "" };
      rows.forEach((tr) => { tr._q = (tr.dataset.q || "").toLowerCase(); });
      bar.hidden = false;
      function render(expandOnActive) {
        const words = st.q.toLowerCase().split(/\s+/).filter(Boolean);
        const active = !!st.filter || words.length > 0;
        if (expandOnActive && active) fold.open = true;
        let shown = 0;
        rows.forEach((tr) => {
          const ok = (!st.filter
            || (st.filter === "rev" && tr.dataset.rev === "1")
            || (st.filter === "dts" && tr.dataset.book === "dts")
            || (st.filter === "qlmg" && tr.dataset.book === "qlmg"))
            && words.every((w) => tr._q.includes(w));
          tr.hidden = !ok;
          if (ok) shown += 1;
        });
        if (empty) empty.hidden = shown > 0;
        if (count) {
          const allTpl = count.dataset.tplAll || "{n}", hitTpl = count.dataset.tplHit || "{k} / {n}";
          count.textContent = (shown === rows.length ? allTpl : hitTpl).replace("{k}", String(shown)).replace("{n}", String(rows.length));
        }
      }
      bar.querySelectorAll(".fc-chip[data-ck]").forEach((b) => b.addEventListener("click", () => {
        const v = b.dataset.v || "";
        st.filter = st.filter === v ? "" : v;
        bar.querySelectorAll(".fc-chip[data-ck]").forEach((x) => {
          const on = (x.dataset.v || "") === st.filter;
          x.classList.toggle("on", on); x.setAttribute("aria-pressed", String(on));
        });
        render(true);
      }));
      if (search) search.addEventListener("input", () => { st.q = search.value; render(true); });
      render(false);
    });
  }

  function setupDuizhaoHub(el) {
    if (el.dataset.ready) return; el.dataset.ready = "1";
    const controls = el.querySelector(".dz-controls"), empty = el.querySelector(".dz-empty");
    const secs = [...el.querySelectorAll("[data-dz-sec]")];
    const cards = [...el.querySelectorAll("[data-dz-card]")];
    const folds = [...el.querySelectorAll("[data-dz-more]")];
    if (!controls || !cards.length) return;
    const search = controls.querySelector("input"), count = controls.querySelector(".dz-count");
    const st = { f: "", q: "" };
    cards.forEach((c) => { c._q = (c.dataset.q || "").toLowerCase(); });
    controls.hidden = false;

    const openHashIfFolded = () => {
      const id = (location.hash || "").slice(1);
      if (!id) return;
      const target = document.getElementById(id);
      if (!target) return;
      const fold = target.closest("[data-dz-more]");
      if (fold && !fold.open) {
        fold.open = true;
        requestAnimationFrame(() => target.scrollIntoView({ behavior: "smooth", block: "center" }));
      }
    };
    window.addEventListener("hashchange", openHashIfFolded);
    openHashIfFolded();

    function render(expandFolds) {
      const words = st.q.toLowerCase().split(/\s+/).filter(Boolean);
      const active = !!st.f || words.length > 0;
      if (expandFolds && active) folds.forEach((f) => { f.open = true; });
      let shown = 0;
      secs.forEach((sec) => {
        let secHit = 0;
        sec.querySelectorAll("[data-dz-card]").forEach((c) => {
          const ok = (!st.f
            || (st.f === "explicit" && c.dataset.prov === "author_explicit")
            || (st.f === "discovery" && c.dataset.prov === "structural_discovery")
            || (st.f === "reviewed" && c.dataset.hasrev === "1"))
            && words.every((w) => c._q.includes(w));
          c.hidden = !ok;
          if (ok) { secHit += 1; shown += 1; }
        });
        sec.querySelectorAll("[data-dz-more]").forEach((fd) => {
          const anyInFold = [...fd.querySelectorAll("[data-dz-card]")].some((c) => !c.hidden);
          fd.hidden = !anyInFold;
        });
        sec.hidden = secHit === 0;
      });
      if (empty) empty.hidden = shown > 0;
      if (count) {
        const allTpl = count.dataset.tplAll || "{n}", hitTpl = count.dataset.tplHit || "{k} / {n}";
        count.textContent = (shown === cards.length ? allTpl : hitTpl).replace("{k}", String(shown)).replace("{n}", String(cards.length));
      }
    }

    controls.querySelectorAll(".fc-chip[data-dz-f]").forEach((b) => b.addEventListener("click", () => {
      const v = b.dataset.dzF || "";
      st.f = st.f === v ? "" : v;
      controls.querySelectorAll(".fc-chip[data-dz-f]").forEach((x) => {
        const on = (x.dataset.dzF || "") === st.f;
        x.classList.toggle("on", on); x.setAttribute("aria-pressed", String(on));
      });
      render(true);
    }));
    if (search) search.addEventListener("input", () => { st.q = search.value; render(true); });
    render(false);
  }

  function init(root) {
    const scope = (root && root.querySelectorAll) ? root : document;
    scope.querySelectorAll("[data-cards]").forEach(setup);
    scope.querySelectorAll("[data-notes-wall]").forEach(setupNotes);
    scope.querySelectorAll("[data-mingren]").forEach(setupMingren);
    scope.querySelectorAll("[data-duizhao-hub]").forEach(setupDuizhaoHub);
    scope.querySelectorAll("[data-fc-dir]").forEach((fd) => {
      if (fd.dataset.ready) return; fd.dataset.ready = "1";
      const checkHash = () => {
        if (!location.hash || location.hash.length < 2) return;
        const t = document.getElementById(decodeURIComponent(location.hash.slice(1)));
        if (t && fd.contains(t)) {
          fd.open = true;
          requestAnimationFrame(() => t.scrollIntoView({ behavior: "smooth", block: "start" }));
        }
      };
      window.addEventListener("hashchange", checkHash);
      checkHash();
    });
    setupChartsHub(scope);
  }
  if (window.document$) window.document$.subscribe(({ body }) => init(body || document));
  else document.addEventListener("DOMContentLoaded", () => init(document));
})();
