/* Amira — progressive enhancement. The site works without JS; this adds polish. */
(function () {
  "use strict";

  /* ---- Theme: respect system, remember choice ------------------------- */
  var root = document.documentElement;
  var KEY = "amira-theme";
  try {
    var saved = localStorage.getItem(KEY);
    if (saved) {
      root.setAttribute("data-theme", saved);
    } else {
      root.removeAttribute("data-theme"); // fall back to prefers-color-scheme
    }
  } catch (e) {}

  var toggle = document.getElementById("themeToggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var current = root.getAttribute("data-theme");
      if (!current) {
        // currently following system — flip to the opposite of what's shown
        current = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
      }
      var next = current === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem(KEY, next); } catch (e) {}
    });
  }

  /* ---- Reading progress bar ------------------------------------------- */
  var bar = document.getElementById("progressBar");
  var article = document.querySelector(".article-body");
  if (bar && article) {
    var update = function () {
      var rect = article.getBoundingClientRect();
      var total = article.offsetHeight - window.innerHeight;
      var passed = Math.min(Math.max(-rect.top, 0), total);
      var pct = total > 0 ? (passed / total) * 100 : 0;
      bar.style.width = pct + "%";
    };
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
  }

  /* ---- Mobile menu ---------------------------------------------------- */
  var menuBtn = document.getElementById("menuToggle");
  var menu = document.getElementById("mobileMenu");
  if (menuBtn && menu) {
    menuBtn.addEventListener("click", function () {
      var open = menu.style.display === "flex";
      menu.style.display = open ? "none" : "flex";
      menu.classList.toggle("hide", open);
    });
  }

  /* ---- Toast auto-dismiss --------------------------------------------- */
  var toasts = document.querySelectorAll(".toast");
  toasts.forEach(function (t) {
    setTimeout(function () {
      t.style.transition = "opacity .4s, transform .4s";
      t.style.opacity = "0";
      t.style.transform = "translateX(20px)";
      setTimeout(function () { t.remove(); }, 400);
    }, 5000);
    t.addEventListener("click", function () { t.remove(); });
  });

  /* ---- Slug-friendly char counter for tip/compose textareas ----------- */
  document.querySelectorAll("[data-counter]").forEach(function (el) {
    var out = document.querySelector(el.getAttribute("data-counter"));
    if (!out) return;
    var sync = function () { out.textContent = el.value.length; };
    el.addEventListener("input", sync);
    sync();
  });
})();
