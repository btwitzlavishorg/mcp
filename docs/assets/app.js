/* Smart Research Assistant MCP — docs interactivity */
(function () {
  "use strict";

  // ---------- Scroll reveal ----------
  var revealTargets = [
    ".hero-grid > div",
    ".terminal",
    ".section-head",
    ".card",
    ".tool-card",
    ".arch-wrap",
    ".step",
    ".security-item",
    ".cta-panel"
  ];

  var revealEls = [];
  revealTargets.forEach(function (selector) {
    Array.prototype.forEach.call(document.querySelectorAll(selector), function (el) {
      if (revealEls.indexOf(el) === -1) revealEls.push(el);
    });
  });

  revealEls.forEach(function (el) {
    el.classList.add("reveal");
    var parent = el.parentElement;
    if (!parent) return;
    var siblings = Array.prototype.filter.call(parent.children, function (child) {
      return child.classList.contains("reveal");
    });
    var index = siblings.indexOf(el);
    if (index > 0) {
      el.style.setProperty("--reveal-delay", Math.min(index * 55, 240) + "ms");
    }
  });

  var prefersReducedMotion = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (revealEls.length) {
    if (prefersReducedMotion || !("IntersectionObserver" in window)) {
      revealEls.forEach(function (el) { el.classList.add("is-visible"); });
    } else {
      var revealObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            revealObserver.unobserve(entry.target);
          }
        });
      }, { threshold: 0.06, rootMargin: "0px 0px -8% 0px" });

      revealEls.forEach(function (el) { revealObserver.observe(el); });
    }
  }

  // ---------- Mobile nav ----------
  var navToggle = document.getElementById("nav-toggle");
  var navLinks = document.getElementById("nav-links");
  if (navToggle && navLinks) {
    navToggle.addEventListener("click", function () {
      var open = navLinks.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", String(open));
    });
    navLinks.addEventListener("click", function (e) {
      if (e.target.tagName === "A") {
        navLinks.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  // ---------- Scroll spy ----------
  var sections = Array.prototype.slice.call(document.querySelectorAll("section[id]"));
  var links = Array.prototype.slice.call(document.querySelectorAll(".nav-links a[href^='#']"));

  function updateActive() {
    var pos = window.scrollY + 140;
    var current = "";
    sections.forEach(function (sec) {
      if (sec.offsetTop <= pos) current = sec.id;
    });
    links.forEach(function (link) {
      link.classList.toggle("active", link.getAttribute("href") === "#" + current);
    });
  }
  if (sections.length) {
    window.addEventListener("scroll", updateActive, { passive: true });
    updateActive();
  }

  // ---------- Copy buttons ----------
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try {
        document.execCommand("copy");
        resolve();
      } catch (err) {
        reject(err);
      } finally {
        document.body.removeChild(ta);
      }
    });
  }

  Array.prototype.forEach.call(document.querySelectorAll(".copy-btn"), function (btn) {
    btn.addEventListener("click", function () {
      var targetSel = btn.getAttribute("data-copy-target");
      var target = targetSel ? document.querySelector(targetSel) : btn.closest(".code-block").querySelector("pre");
      if (!target) return;
      var text = target.innerText.replace(/\n$/, "");
      copyText(text).then(function () {
        var original = btn.textContent;
        btn.textContent = "Copied";
        btn.classList.add("copied");
        setTimeout(function () {
          btn.textContent = original;
          btn.classList.remove("copied");
        }, 1600);
      }).catch(function () {
        btn.textContent = "Failed";
        setTimeout(function () { btn.textContent = "Copy"; }, 1600);
      });
    });
  });

  // ---------- Tool explorer ----------
  var toolCards = Array.prototype.slice.call(document.querySelectorAll(".tool-card"));
  var toolSearch = document.getElementById("tool-search");
  var pills = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
  var emptyState = document.getElementById("tool-empty");
  var countLabel = document.getElementById("tool-count");
  var activeCategory = "all";

  function applyFilters() {
    var q = (toolSearch ? toolSearch.value : "").trim().toLowerCase();
    var visible = 0;
    toolCards.forEach(function (card) {
      var cat = card.getAttribute("data-category");
      var hay = (card.textContent + " " + (card.getAttribute("data-keywords") || "")).toLowerCase();
      var matchesCat = activeCategory === "all" || cat === activeCategory;
      var matchesQuery = !q || hay.indexOf(q) !== -1;
      var show = matchesCat && matchesQuery;
      card.style.display = show ? "" : "none";
      if (show) visible++;
    });
    if (emptyState) emptyState.style.display = visible ? "none" : "block";
    if (countLabel) {
      var total = toolCards.length;
      countLabel.textContent = visible === total
        ? total + " tools"
        : "Showing " + visible + " of " + total + " tools";
    }
  }

  if (toolSearch) {
    toolSearch.addEventListener("input", applyFilters);
    toolSearch.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        toolSearch.value = "";
        applyFilters();
      }
    });
  }

  pills.forEach(function (pill) {
    pill.setAttribute("aria-pressed", pill.getAttribute("data-filter") === activeCategory ? "true" : "false");
    pill.addEventListener("click", function () {
      activeCategory = pill.getAttribute("data-filter");
      pills.forEach(function (p) {
        var isActive = p === pill;
        p.classList.toggle("active", isActive);
        p.setAttribute("aria-pressed", String(isActive));
      });
      applyFilters();
    });
  });

  if (toolCards.length) applyFilters();
})();
