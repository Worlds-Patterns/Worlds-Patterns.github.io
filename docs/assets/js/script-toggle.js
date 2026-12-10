/* 简体阅读 / 繁体底本 切换。底本页由构建时生成两份文本，这里只切换显示并记住选择。 */
(function () {
  var KEY = "wp-script";
  function apply(root, which) {
    root.querySelectorAll(".sc-simp").forEach(function (el) { el.hidden = which !== "simp"; });
    root.querySelectorAll(".sc-trad").forEach(function (el) { el.hidden = which !== "trad"; });
    root.querySelectorAll(".sc-bar button").forEach(function (b) {
      var on = b.getAttribute("data-sc") === which;
      b.classList.toggle("sc-on", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }
  function init() {
    var bar = document.querySelector(".sc-bar");
    if (!bar) return;
    var saved = null;
    try { saved = localStorage.getItem(KEY); } catch (e) {}
    apply(document, saved === "trad" ? "trad" : "simp");
    bar.addEventListener("click", function (ev) {
      var b = ev.target.closest("button[data-sc]");
      if (!b) return;
      var which = b.getAttribute("data-sc");
      try { localStorage.setItem(KEY, which); } catch (e) {}
      apply(document, which);
    });
  }
  if (window.document$ && window.document$.subscribe) window.document$.subscribe(init);
  else if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
