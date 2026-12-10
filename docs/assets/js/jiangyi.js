/* 讲义图鉴：头像切换人物卡；十神页再加「选日干」，五组的颜色和所指的字跟着变。
   没有脚本时所有人物卡依次排开（见 hooks/jiangyi.py），这里只做切换。 */
(function () {
  const WX = ["wood", "fire", "earth", "metal", "water"], GAN = "甲乙丙丁戊己庚辛壬癸";
  function setup(el) {
    if (el.dataset.ready) return; el.dataset.ready = "1";
    const avs = [...el.querySelectorAll(".jy-av")], sheets = [...el.querySelectorAll(".jy-sheet")], n = sheets.length;
    let cur = 0;
    function show(i, focus) {
      cur = (i + n) % n;
      avs.forEach((a, k) => { a.classList.toggle("on", k === cur); a.setAttribute("aria-pressed", k === cur); });
      sheets.forEach((s, k) => { s.hidden = k !== cur; });
      if (focus) avs[cur].focus({ preventScroll: true });
    }
    avs.forEach((a, k) => a.addEventListener("click", () => show(k)));
    el.querySelectorAll("[data-go]").forEach((b) => b.addEventListener("click", () => { show(cur + +b.dataset.go); el.scrollIntoView({ block: "nearest", behavior: "smooth" }); }));
    el.querySelector(".jy-roster").addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight") { e.preventDefault(); show(cur + 1, true); }
      if (e.key === "ArrowLeft") { e.preventDefault(); show(cur - 1, true); }
    });
    // 十神页：日干一变，五组各落在哪一行、是哪些字，跟着变
    const day = el.querySelector(".jy-day");
    if (day) {
      const table = JSON.parse(el.dataset.gods), btns = [...day.querySelectorAll("button")];
      const pick = (d) => {
        btns.forEach((b, k) => b.classList.toggle("on", k === d));
        el.querySelectorAll("[data-off]").forEach((x) => x.style.setProperty("--k", `var(--jy-${WX[(Math.floor(d / 2) + +x.dataset.off) % 5]})`));
        el.querySelectorAll(".jy-dayname").forEach((x) => (x.textContent = GAN[d]));
        el.querySelectorAll(".jy-cur").forEach((x) => (x.querySelector("span").textContent = table[x.dataset.god][d]));
      };
      btns.forEach((b, k) => b.addEventListener("click", () => pick(k)));
      pick(0);
    }
    const at = sheets.findIndex((s) => "#" + s.id === decodeURIComponent(location.hash));
    show(at >= 0 ? at : 0);
    requestAnimationFrame(() => el.classList.add("live"));
  }
  // 首页预览：十天干 / 十神 两个图鉴之间切换
  function tabs(el) {
    if (el.dataset.ready) return; el.dataset.ready = "1";
    const bs = [...el.querySelectorAll(".jy-tabs button")], ps = [...el.querySelectorAll(".jy-pane")];
    const pick = (k) => { bs.forEach((b, j) => { b.classList.toggle("on", j === k); b.setAttribute("aria-selected", j === k); }); ps.forEach((p, j) => { p.hidden = j !== k; }); };
    bs.forEach((b, k) => b.addEventListener("click", () => pick(k)));
    pick(0);
  }
  const init = (root) => { root.querySelectorAll("[data-jy]").forEach(setup); root.querySelectorAll("[data-jy-tabs]").forEach(tabs); };
  if (window.document$) document$.subscribe(({ body }) => init(body));
  else document.addEventListener("DOMContentLoaded", () => init(document.body));
})();
