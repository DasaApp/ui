/**
 * Dasa UI v3 — Zero-Build Vanilla JS Runtime
 * Theme (light/dark), OKLCH Palette, 8dp Density, Toast, Modal, Split Button, OTP helper.
 */
(function (global) {
  'use strict';

  const root = document.documentElement;
  const STORAGE_KEY = 'dasa_ui_v3_prefs';

  function loadPrefs() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return;
      const p = JSON.parse(raw);
      if (p.theme) root.setAttribute('data-theme', p.theme);
      if (p.palette) root.setAttribute('data-palette', p.palette);
      if (p.density) root.setAttribute('data-density', p.density);
    } catch (_) {}
  }

  function savePrefs() {
    try {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({
          theme: root.getAttribute('data-theme') || 'light',
          palette: root.getAttribute('data-palette') || 'dasa',
          density: root.getAttribute('data-density') || 'comfortable',
        })
      );
    } catch (_) {}
  }

  function getEffectiveTheme() {
    const attr = root.getAttribute('data-theme');
    if (attr === 'dark' || attr === 'light') return attr;
    return global.matchMedia && global.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  const ICON_MOON = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
  const ICON_SUN = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>';

  function syncControlButtons() {
    const isDark = getEffectiveTheme() === 'dark';
    const themeBtn = document.getElementById('themeToggle') || document.getElementById('index-theme-toggle');
    if (themeBtn) {
      themeBtn.innerHTML = isDark ? ICON_SUN : ICON_MOON;
      themeBtn.setAttribute('aria-pressed', String(isDark));
      themeBtn.title = isDark ? 'Beralih ke Mode Terang' : 'Beralih ke Mode Gelap';
    }
    const densityBtn = document.getElementById('densityToggle');
    if (densityBtn) {
      const isCompact = (root.getAttribute('data-density') || 'comfortable') === 'compact';
      densityBtn.setAttribute('aria-pressed', String(isCompact));
      densityBtn.title = isCompact ? 'Kepadatan: Compact (klik untuk Comfortable)' : 'Kepadatan: Comfortable (klik untuk Compact)';
    }
  }

  const DasaUI = {
    setTheme(theme) {
      root.setAttribute('data-theme', theme);
      savePrefs();
      syncControlButtons();
    },
    toggleTheme() {
      const next = getEffectiveTheme() === 'dark' ? 'light' : 'dark';
      this.setTheme(next);
      return next;
    },
    setPalette(palette) {
      root.setAttribute('data-palette', palette);
      savePrefs();
    },
    setDensity(density) {
      root.setAttribute('data-density', density);
      savePrefs();
      syncControlButtons();
    },
    toast(message, durationMs = 2800) {
      let stack = document.getElementById('toastStack');
      if (!stack) {
        stack = document.createElement('div');
        stack.id = 'toastStack';
        stack.className = 'toast-stack';
        stack.setAttribute('aria-live', 'polite');
        document.body.appendChild(stack);
      }
      const el = document.createElement('div');
      el.className = 'toast';
      el.textContent = message;
      stack.appendChild(el);
      setTimeout(() => {
        el.style.opacity = '0';
        el.style.transition = 'opacity 250ms ease';
      }, durationMs);
      setTimeout(() => el.remove(), durationMs + 300);
    },
    initSplitButtons(scope = document) {
      scope.querySelectorAll('.split-btn').forEach((wrap) => {
        const toggle = wrap.querySelector('.split-btn__toggle');
        const menu = wrap.querySelector('.split-btn__menu');
        if (!toggle || !menu) return;
        toggle.addEventListener('click', (e) => {
          e.stopPropagation();
          menu.classList.toggle('is-open');
        });
      });
      document.addEventListener('click', () => {
        document.querySelectorAll('.split-btn__menu.is-open').forEach((m) => m.classList.remove('is-open'));
      });
    },
    initOtpInputs(containerSelector = '.otp-row') {
      document.querySelectorAll(containerSelector).forEach((row) => {
        const inputs = Array.from(row.querySelectorAll('.otp-input'));
        inputs.forEach((inp, idx) => {
          inp.addEventListener('input', () => {
            inp.value = inp.value.replace(/\D/g, '').slice(0, 1);
            if (inp.value && idx < inputs.length - 1) inputs[idx + 1].focus();
          });
          inp.addEventListener('keydown', (e) => {
            if (e.key === 'Backspace' && !inp.value && idx > 0) inputs[idx - 1].focus();
          });
        });
      });
    },
    init() {
      loadPrefs();
      syncControlButtons();
      this.initSplitButtons();
      this.initOtpInputs();
    },
  };

  global.DasaUI = DasaUI;
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => DasaUI.init());
  } else {
    DasaUI.init();
  }
})(window);
