/* Interactive terminology popovers & Mandarin speech synthesis helper (English & Glossary pages). */
(function () {
  const SRC = (document.currentScript && document.currentScript.src) || "";
  const BASE = SRC.replace(/assets\/js\/terminology\.js.*$/, "");
  const isEn = () => (document.documentElement.lang || "").startsWith("en");

  let termsP = null;
  function loadTerms() {
    if (!termsP) {
      termsP = fetch(BASE + "assets/data/terminology.json")
        .then((r) => (r.ok ? r.json() : { terms: [] }))
        .then((data) => {
          const map = Object.create(null);
          for (const t of data.terms || []) map[t.id] = t;
          return map;
        })
        .catch(() => Object.create(null));
    }
    return termsP;
  }

  function speakHanzi(text, btn) {
    if (!text || !("speechSynthesis" in window)) return;
    try {
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = "zh-CN";
      u.rate = 0.88;
      if (btn) {
        btn.classList.add("speaking");
        u.onend = u.onerror = () => btn.classList.remove("speaking");
      }
      window.speechSynthesis.speak(u);
    } catch (e) {}
  }

  const esc = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  let pop = null;
  let activeEl = null;
  let hideTimer = null;
  let pinned = false;
  let reqSeq = 0;

  function ensurePop() {
    if (!pop) {
      pop = document.createElement("div");
      pop.className = "wp-term-pop";
      pop.setAttribute("role", "dialog");
      pop.setAttribute("aria-live", "polite");
      pop.hidden = true;
      pop.addEventListener("mouseenter", () => { if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; } });
      pop.addEventListener("mouseleave", () => scheduleHide());
      pop.addEventListener("click", (e) => {
        const sb = e.target.closest(".wp-speak");
        if (sb) { e.stopPropagation(); speakHanzi(sb.dataset.speak, sb); }
        const cb = e.target.closest(".wp-pop-close");
        if (cb) { e.stopPropagation(); hidePop(); }
      });
      document.body.appendChild(pop);
    }
    return pop;
  }

  function hidePop() {
    reqSeq++;
    if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; }
    pinned = false;
    if (pop) pop.hidden = true;
    if (activeEl) { activeEl.classList.remove("active"); activeEl = null; }
  }

  function scheduleHide() {
    if (pinned) return;
    if (hideTimer) clearTimeout(hideTimer);
    hideTimer = setTimeout(hidePop, 240);
  }

  function formatCoord(t) {
    const st = t.structure || {};
    const bits = [];
    if (st.epistemic_type) bits.push("Type " + st.epistemic_type);
    if (typeof st.phase_offset === "number") {
      bits.push("Δ = +" + st.phase_offset + (st.polarity_relation ? " (" + st.polarity_relation + ")" : ""));
    }
    if (st.formula) bits.push(st.formula);
    if (st.bits) bits.push("bits " + st.bits);
    return bits.join(" · ");
  }

  function positionPop(target) {
    const p = ensurePop();
    p.hidden = false;
    const rect = target.getBoundingClientRect();
    const pw = Math.min(340, window.innerWidth - 20);
    p.style.width = pw + "px";
    const ph = p.offsetHeight || 160;
    let left = rect.left + window.scrollX;
    if (left + pw > window.innerWidth + window.scrollX - 10) {
      left = Math.max(10, window.innerWidth + window.scrollX - pw - 10);
    }
    if (left < 10) left = 10;
    let top = rect.bottom + window.scrollY + 8;
    if (rect.bottom + ph + 16 > window.innerHeight && rect.top - ph - 12 > 0) {
      top = rect.top + window.scrollY - ph - 8;
    }
    p.style.left = left + "px";
    p.style.top = top + "px";
  }

  async function showTerm(el, pin) {
    if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; }
    const tid = el.dataset.term;
    if (!tid) return;
    const seq = ++reqSeq;
    const map = await loadTerms();
    if (seq !== reqSeq) return;
    const t = map[tid];
    if (!t) return;
    if (activeEl && activeEl !== el) activeEl.classList.remove("active");
    activeEl = el;
    pinned = !!pin;
    el.classList.add("active");

    const en = isEn();
    const pron = t.pronunciation_en ? `<code class="wp-pron">[${esc(t.pronunciation_en)}]</code>` : "";
    const pnote = t.pronunciation_note_en ? `<span class="wp-pron-note">(${esc(t.pronunciation_note_en)})</span>` : "";
    const coord = formatCoord(t);
    const openBadge = t.open_definition ? `<span class="wp-tc-open">${en ? "Open definition" : "开放定义"}</span>` : "";
    const subs = (t.sub_roles || []).map((sid) => map[sid]).filter(Boolean);
    const subHtml = subs.length
      ? `<div class="wp-pop-subs">${subs.map((st) => `<span><b>${esc(st.display_en)}</b> <code class="wp-pron">[${esc(st.pronunciation_en)}]</code></span>`).join("")}</div>`
      : "";
    const aliases = (t.legacy_aliases || []).length
      ? `<div class="wp-pop-al">Legacy aliases: ${esc(t.legacy_aliases.join(", "))}</div>`
      : "";
    const glossaryHref = BASE + (en ? "en/" : "") + "concepts/glossary/#" + tid.replace(/\./g, "-");

    const p = ensurePop();
    p.innerHTML =
      `<div class="wp-pop-head">` +
      `<div class="wp-pop-title"><b>${esc(en ? t.display_en : t.hanzi)}</b>${pron}${pnote}<button type="button" class="wp-speak" data-speak="${esc(t.hanzi)}" aria-label="Pronounce ${esc(t.hanzi)}">🔊</button></div>` +
      `<button type="button" class="wp-pop-close" aria-label="Close">×</button>` +
      `</div>` +
      (coord || openBadge ? `<div class="wp-pop-meta">${coord ? `<span class="wp-gl-coord">${esc(coord)}</span>` : ""}${openBadge}</div>` : "") +
      `<p class="wp-pop-def">${esc(en ? t.definition_en : t.definition_zh)}</p>` +
      subHtml +
      aliases +
      `<div class="wp-pop-foot"><span>${esc(t.pinyin_tones || t.pinyin)}</span><a href="${esc(glossaryHref)}">${en ? "Glossary →" : "术语表 →"}</a></div>`;
    positionPop(el);
  }

  let globalWired = false;
  function wireGlobal() {
    if (globalWired) return;
    globalWired = true;
    document.addEventListener("click", (e) => {
      const sb = e.target.closest(".wp-speak");
      if (sb && (!pop || !pop.contains(sb))) {
        e.preventDefault();
        e.stopPropagation();
        speakHanzi(sb.dataset.speak, sb);
        return;
      }
      const tm = e.target.closest(".wp-term");
      if (tm) {
        e.preventDefault();
        e.stopPropagation();
        if (activeEl === tm && pop && !pop.hidden && pinned) hidePop();
        else showTerm(tm, true);
        return;
      }
      if (pop && !pop.hidden && !pop.contains(e.target)) hidePop();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") hidePop();
      if ((e.key === "Enter" || e.key === " ") && document.activeElement && document.activeElement.classList.contains("wp-term")) {
        e.preventDefault();
        showTerm(document.activeElement, true);
      }
    });
  }

  function init(root) {
    wireGlobal();
    hidePop();
    if (root.querySelector(".wp-term")) loadTerms();
    root.querySelectorAll(".wp-term").forEach((el) => {
      if (el.dataset.wpBound) return;
      el.dataset.wpBound = "1";
      el.addEventListener("mouseenter", () => {
        if (!pinned && window.matchMedia && window.matchMedia("(hover: hover)").matches) showTerm(el, false);
      });
      el.addEventListener("mouseleave", () => {
        if (!pinned && window.matchMedia && window.matchMedia("(hover: hover)").matches) scheduleHide();
      });
    });
  }

  if (window.document$) document$.subscribe(({ body }) => init(body));
  else document.addEventListener("DOMContentLoaded", () => init(document.body));
})();
