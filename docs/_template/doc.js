(function () {
  "use strict";
  var root = document.documentElement;
  var KEY = "dasa-doc-theme";
  var LABEL = { auto: "Otomatis", light: "Terang", dark: "Gelap" };

  function stored() {
    try { var t = localStorage.getItem(KEY); return t === "light" || t === "dark" ? t : "auto"; } catch (e) { return "auto"; }
  }
  function apply(mode) {
    if (mode === "auto") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", mode);
    try { if (mode === "auto") localStorage.removeItem(KEY); else localStorage.setItem(KEY, mode); } catch (e) {}
    var b = document.getElementById("theme-toggle");
    if (b) b.textContent = "Tema: " + LABEL[mode];
  }
  var mode = stored();
  apply(mode);
  document.getElementById("theme-toggle").addEventListener("click", function () {
    mode = mode === "auto" ? "light" : mode === "light" ? "dark" : "auto";
    apply(mode);
  });
  document.getElementById("print-btn").addEventListener("click", function () { window.print(); });

  /* Daftar isi: laci di layar sempit */
  var toc = document.getElementById("doc-toc");
  var openBtn = document.getElementById("toc-open");
  var backdrop = document.getElementById("toc-backdrop");
  function setToc(open) {
    toc.classList.toggle("is-open", open);
    backdrop.classList.toggle("is-open", open);
    openBtn.setAttribute("aria-expanded", open ? "true" : "false");
  }
  openBtn.addEventListener("click", function () { setToc(!toc.classList.contains("is-open")); });
  backdrop.addEventListener("click", function () { setToc(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") setToc(false); });
  toc.addEventListener("click", function (e) { if (e.target.closest("a")) setToc(false); });

  /* Sorot bagian aktif */
  var links = {};
  toc.querySelectorAll("a[href^='#']").forEach(function (a) { links[a.getAttribute("href").slice(1)] = a; });
  var heads = Array.prototype.slice.call(document.querySelectorAll("main h2[id], main h3[id]"));
  function setActive(id) {
    Object.keys(links).forEach(function (k) { links[k].classList.toggle("is-active", k === id); });
    var a = links[id];
    if (a && toc.scrollHeight > toc.clientHeight) {
      var r = a.getBoundingClientRect(), tr = toc.getBoundingClientRect();
      if (r.top < tr.top || r.bottom > tr.bottom) a.scrollIntoView({ block: "nearest" });
    }
  }
  function onScroll() {
    var cur = heads.length ? heads[0].id : null;
    for (var i = 0; i < heads.length; i++) {
      if (heads[i].getBoundingClientRect().top <= 96) cur = heads[i].id; else break;
    }
    if (cur) setActive(cur);
  }
  var ticking = false;
  window.addEventListener("scroll", function () {
    if (ticking) return; ticking = true;
    requestAnimationFrame(function () { ticking = false; onScroll(); });
  }, { passive: true });
  onScroll();

  /* Tabel lebar bisa difokus keyboard */
  document.querySelectorAll(".tbl").forEach(function (t) { t.setAttribute("tabindex", "0"); });
})();
