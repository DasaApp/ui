/* Dasa Design System — skrip opsional (vanilla, tanpa dependensi, ~2 KB).
 *
 * Seluruh sistem tetap CSS-only; skrip ini HANYA diperlukan untuk perilaku alert:
 *   - tombol tutup:        <button class="alert__close" data-alert-close aria-label="Tutup">×</button>
 *   - tutup otomatis:      <div class="alert alert--success alert--dismissible" data-autoclose="5000">
 *     (data-autoclose="true" = 5000 ms; hitung mundur berhenti selagi kursor/fokus ada di alert,
 *      dan indikator waktu .alert__progress ditambahkan otomatis)
 *
 * Tanpa skrip ini, alert tampil normal dan tombol tutup tidak berfungsi. Sertakan sekali:
 *   <script src="dasa-ui.js" defer></script>
 *
 * Alert yang ditambahkan belakangan (HTMX, fetch, dsb.) diinisialisasi otomatis.
 * Peristiwa (bubbles pada .alert):
 *   dasa:alert-close   — sebelum ditutup; `event.preventDefault()` membatalkan
 *   dasa:alert-removed — di `document`, setelah alert dilepas dari DOM (tata letak bergeser)
 * API: window.DasaUI.dismissAlert(el), window.DasaUI.initAlerts(root), window.DasaUI.toast(msg, opts)
 *
 * v2 menambah: DasaUI.toast, tutup dropdown saat klik luar/Escape, dan tutup menu navbar
 * collapsible saat link diklik/Escape. Komponen lain (accordion, switch, navbar) tetap CSS-only.
 */
(function () {
  "use strict";

  var DEFAULT_AUTOCLOSE_MS = 5000;
  var LEAVE_MS = 250;

  function reducedMotion() {
    return !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function dismissAlert(alert) {
    if (!alert || alert.dataset.dasaLeaving) return;
    var event = new CustomEvent("dasa:alert-close", { bubbles: true, cancelable: true });
    if (!alert.dispatchEvent(event)) return;
    alert.dataset.dasaLeaving = "1";
    window.clearTimeout(alert._dasaTimer);
    // max-height awal diperlukan agar transisi ke 0 berjalan (CSS: .alert--leaving).
    alert.style.maxHeight = alert.offsetHeight + "px";
    void alert.offsetHeight; // paksa reflow
    alert.classList.add("alert--leaving");
    window.setTimeout(
      function () {
        alert.remove();
        document.dispatchEvent(new CustomEvent("dasa:alert-removed"));
      },
      reducedMotion() ? 0 : LEAVE_MS
    );
  }

  function autocloseMs(alert) {
    var raw = alert.getAttribute("data-autoclose");
    if (raw === null || raw === "false" || raw === "0") return 0;
    var ms = parseInt(raw, 10);
    return ms > 0 ? ms : DEFAULT_AUTOCLOSE_MS;
  }

  function initAlert(alert) {
    if (alert.dataset.dasaReady) return;
    alert.dataset.dasaReady = "1";

    var total = autocloseMs(alert);
    if (!total) return;

    var remaining = total;
    var startedAt = 0;

    alert.style.setProperty("--alert-duration", total + "ms");
    if (!alert.querySelector(".alert__progress")) {
      var bar = document.createElement("span");
      bar.className = "alert__progress";
      bar.setAttribute("aria-hidden", "true");
      alert.appendChild(bar);
    }

    function start() {
      startedAt = Date.now();
      alert._dasaTimer = window.setTimeout(function () {
        dismissAlert(alert);
      }, remaining);
    }
    function pause() {
      window.clearTimeout(alert._dasaTimer);
      remaining = Math.max(remaining - (Date.now() - startedAt), 0);
    }

    // Selaras dengan CSS (.alert:hover/:focus-within menjeda animasi indikator waktu).
    alert.addEventListener("mouseenter", pause);
    alert.addEventListener("mouseleave", start);
    alert.addEventListener("focusin", pause);
    alert.addEventListener("focusout", function (e) {
      if (!alert.contains(e.relatedTarget)) start();
    });
    start();
  }

  function initAlerts(root) {
    (root || document)
      .querySelectorAll(".alert[data-autoclose], .alert--dismissible")
      .forEach(initAlert);
  }

  document.addEventListener("click", function (event) {
    var button = event.target.closest && event.target.closest("[data-alert-close]");
    if (!button) return;
    dismissAlert(button.closest(".alert"));
  });

  function initTabs(root) {
    var scope = root || document;
    var lists = [];
    if (scope.matches && scope.matches('.tabs[role="tablist"]')) lists.push(scope);
    if (scope.querySelectorAll) {
      scope.querySelectorAll('.tabs[role="tablist"]').forEach(function (el) { lists.push(el); });
    }
    lists.forEach(function (tablist) {
      if (tablist.dataset.dasaTabsReady) return;
      tablist.dataset.dasaTabsReady = "1";
      var tabs = Array.prototype.slice.call(tablist.querySelectorAll('.tabs__link[role="tab"]'));
      if (!tabs.length) return;

      function activateTab(tab, moveFocus) {
        tabs.forEach(function (t) {
          var selected = t === tab;
          t.classList.toggle("tabs__link--active", selected);
          t.setAttribute("aria-selected", selected ? "true" : "false");
          t.setAttribute("tabindex", selected ? "0" : "-1");
          var panelId = t.getAttribute("aria-controls");
          var panel = panelId ? document.getElementById(panelId) : null;
          if (panel) {
            if (selected) panel.removeAttribute("hidden");
            else panel.setAttribute("hidden", "");
          }
        });
        if (moveFocus) tab.focus();
      }

      var initial =
        tabs.find(function (t) { return t.getAttribute("aria-selected") === "true"; }) ||
        tabs.find(function (t) { return t.classList.contains("tabs__link--active"); }) ||
        tabs[0];
      activateTab(initial, false);

      tablist.addEventListener("click", function (event) {
        var tab = event.target.closest && event.target.closest('.tabs__link[role="tab"]');
        if (!tab || tabs.indexOf(tab) === -1) return;
        activateTab(tab, false);
      });

      tablist.addEventListener("keydown", function (event) {
        var tab = event.target.closest && event.target.closest('.tabs__link[role="tab"]');
        if (!tab) return;
        var idx = tabs.indexOf(tab);
        if (idx === -1) return;
        var nextIdx = -1;
        if (event.key === "ArrowRight") nextIdx = (idx + 1) % tabs.length;
        else if (event.key === "ArrowLeft") nextIdx = (idx - 1 + tabs.length) % tabs.length;
        else if (event.key === "Home") nextIdx = 0;
        else if (event.key === "End") nextIdx = tabs.length - 1;
        if (nextIdx !== -1) {
          event.preventDefault();
          activateTab(tabs[nextIdx], true);
        }
      });
    });
  }

  function resolveModal(target) {
    return typeof target === "string" ? document.getElementById(target) : target;
  }

  function focusableInModal(modal) {
    var selector = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
    return Array.prototype.slice.call(modal.querySelectorAll(selector)).filter(function (el) {
      return el.offsetParent !== null || el === document.activeElement;
    });
  }

  function restoreModalFocus(modal) {
    var trigger = modal._dasaTrigger;
    modal._dasaTrigger = null;
    if (trigger && typeof trigger.focus === "function" && document.contains(trigger)) {
      trigger.focus();
    }
  }

  function openModal(idOrEl, triggerEl) {
    var modal = resolveModal(idOrEl);
    if (!modal) return null;
    modal._dasaTrigger = triggerEl || document.activeElement;
    if (modal.tagName === "DIALOG" && typeof modal.showModal === "function") {
      if (!modal.open) modal.showModal();
    } else {
      modal.setAttribute("open", "");
      modal.classList.add("is-open");
    }
    var items = focusableInModal(modal);
    if (items.length) items[0].focus();
    else {
      if (!modal.hasAttribute("tabindex")) modal.setAttribute("tabindex", "-1");
      modal.focus();
    }
    return modal;
  }

  function closeModal(idOrEl) {
    var modal = resolveModal(idOrEl);
    if (!modal) return;
    if (modal.tagName === "DIALOG" && typeof modal.close === "function") {
      if (modal.open) modal.close();
    } else {
      modal.removeAttribute("open");
      modal.classList.remove("is-open");
      restoreModalFocus(modal);
    }
  }

  function initModals(root) {
    var scope = root || document;
    if (!initModals._bound) {
      initModals._bound = true;
      document.addEventListener("click", function (event) {
        var openTrigger = event.target.closest && event.target.closest("[data-modal-open]");
        if (openTrigger) {
          openModal(openTrigger.getAttribute("data-modal-open"), openTrigger);
          return;
        }
        var closeTrigger = event.target.closest && event.target.closest("[data-modal-close]");
        if (closeTrigger) {
          var host = closeTrigger.closest("dialog.modal, .modal.is-open, .modal__overlay");
          if (host) closeModal(host.classList.contains("modal__overlay") ? host.querySelector(".modal") || host : host);
          return;
        }
        if (event.target.matches && event.target.matches("dialog.modal[open]")) {
          var rect = event.target.getBoundingClientRect();
          var inside = event.clientX >= rect.left && event.clientX <= rect.right && event.clientY >= rect.top && event.clientY <= rect.bottom;
          if (!inside) closeModal(event.target);
        }
      });
      document.addEventListener("keydown", function (event) {
        var active = document.querySelector("dialog.modal[open], .modal.is-open");
        if (!active) return;
        if (event.key === "Escape" && active.tagName !== "DIALOG") {
          closeModal(active);
          return;
        }
        if (event.key === "Tab") {
          var items = focusableInModal(active);
          if (!items.length) {
            event.preventDefault();
            return;
          }
          var first = items[0];
          var last = items[items.length - 1];
          if (event.shiftKey && (document.activeElement === first || !active.contains(document.activeElement))) {
            event.preventDefault();
            last.focus();
          } else if (!event.shiftKey && (document.activeElement === last || !active.contains(document.activeElement))) {
            event.preventDefault();
            first.focus();
          }
        }
      });
    }
    var dialogs = [];
    if (scope.matches && scope.matches("dialog.modal")) dialogs.push(scope);
    if (scope.querySelectorAll) {
      scope.querySelectorAll("dialog.modal").forEach(function (d) { dialogs.push(d); });
    }
    dialogs.forEach(function (dlg) {
      if (dlg.dataset.dasaModalReady) return;
      dlg.dataset.dasaModalReady = "1";
      dlg.addEventListener("close", function () {
        restoreModalFocus(dlg);
      });
    });
  }

  function boot() {
    initAlerts(document);
    initTabs(document);
    initModals(document);
    if (!window.MutationObserver) return;
    new MutationObserver(function (mutations) {
      mutations.forEach(function (mutation) {
        mutation.addedNodes.forEach(function (node) {
          if (node.nodeType !== 1) return;
          if (node.matches && node.matches(".alert[data-autoclose], .alert--dismissible")) initAlert(node);
          if (node.querySelectorAll) initAlerts(node);
          initTabs(node);
          initModals(node);
        });
      });
    }).observe(document.body, { childList: true, subtree: true });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }

  /* -- v2: dropdown & navbar collapsible -------------------------------------- */
  function closeMenus(except) {
    document.querySelectorAll("details.dropdown[open]").forEach(function (d) {
      if (!except || !d.contains(except)) d.removeAttribute("open");
    });
  }
  document.addEventListener("click", function (event) {
    closeMenus(event.target);
    var link = event.target.closest && event.target.closest(".navbar--collapsible .navbar__links a");
    var sbLink = event.target.closest && event.target.closest(".sidebar__nav a");
    if (sbLink) {
      var sbToggle = sbLink.closest(".app-shell").querySelector(".sidebar-toggle-input");
      if (sbToggle) sbToggle.checked = false;
    }
    if (link) {
      var toggle = link.closest(".navbar").querySelector(".navbar__toggle-input");
      if (toggle) toggle.checked = false;
    }
  });
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    closeMenus(null);
    document.querySelectorAll(".navbar__toggle-input:checked, .sidebar-toggle-input:checked").forEach(function (t) { t.checked = false; });
  });

  /* -- v2: toast --------------------------------------------------------------
   * DasaUI.toast("Pesan", { type: "success|info|warning|danger", title: "Judul", duration: 5000,
   *   position: "top-left|top-center|top-right|bottom-left|bottom-center|bottom-right|center" })
   * duration 0 = tidak tertutup otomatis. Teks disisipkan via textContent (aman dari XSS). */
  function toast(message, options) {
    options = options || {};
    var type = options.type || "info";
    var duration = options.duration === undefined ? DEFAULT_AUTOCLOSE_MS : options.duration;
    var position = options.position || toast.position;
    var region = document.querySelector(".toast-region[data-position=\"" + position + "\"]");
    if (!region) {
      region = document.createElement("div");
      region.className = "toast-region";
      region.setAttribute("data-position", position);
      region.setAttribute("role", "status");
      region.setAttribute("aria-live", "polite");
      document.body.appendChild(region);
    }
    var el = document.createElement("div");
    el.className = "alert alert--" + type + " alert--dismissible";
    if (duration > 0) el.setAttribute("data-autoclose", String(duration));
    var dot = document.createElement("span");
    dot.className = "alert__dot";
    var body = document.createElement("div");
    if (options.title) {
      var title = document.createElement("p");
      title.className = "alert__title";
      title.textContent = options.title;
      body.appendChild(title);
    }
    var text = document.createElement("p");
    text.textContent = message;
    body.appendChild(text);
    var close = document.createElement("button");
    close.type = "button";
    close.className = "alert__close";
    close.setAttribute("data-alert-close", "");
    close.setAttribute("aria-label", "Tutup");
    close.textContent = "\u00d7";
    el.appendChild(dot);
    el.appendChild(body);
    el.appendChild(close);
    region.appendChild(el);
    return el;
  }
  /* Posisi bawaan semua toast; ubah sekali: DasaUI.toast.position = "top-center" */
  toast.position = "bottom-right";
  document.addEventListener("dasa:alert-removed", function () {
    document.querySelectorAll(".toast-region").forEach(function (region) {
      if (!region.children.length) region.remove();
    });
  });
  window.DasaUI = { dismissAlert: dismissAlert, initAlerts: initAlerts, initTabs: initTabs, openModal: openModal, closeModal: closeModal, initModals: initModals, toast: toast };
})();

/* Palet pastel (opsional): klik elemen [data-set-palette="mint|sky|..."] untuk mengganti
   atribut data-palette pada <html>; nilai "" atau "dasa" mengembalikan tema Dasa bawaan.
   Hanya mengubah tampilan sementara (tanpa penyimpanan); aplikasi yang ingin menyimpan
   pilihan menulis atribut data-palette dari server atau penyimpanan miliknya sendiri. */
(function () {
  document.addEventListener("click", function (event) {
    var trigger = event.target.closest ? event.target.closest("[data-set-palette]") : null;
    if (!trigger) return;
    var value = trigger.getAttribute("data-set-palette");
    var root = document.documentElement;
    if (!value || value === "dasa") root.removeAttribute("data-palette");
    else root.setAttribute("data-palette", value);
    document.dispatchEvent(new CustomEvent("dasa:palette-changed", { detail: { palette: value || "dasa" } }));
  });
})();
