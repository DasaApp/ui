/**
 * Custom Element <dasa-a2ui-surface> (Light DOM)
 * Membungkus DasaA2UIRuntime agar dapat disematkan langsung di HTML statis,
 * Django templates, atau Django-Cotton + HTMX tanpa build/bundler.
 */
(function (global) {
  "use strict";

  if (!global.customElements || global.customElements.get("dasa-a2ui-surface")) {
    return;
  }

  class DasaA2UISurfaceElement extends HTMLElement {
    static get observedAttributes() {
      return ["palette", "theme", "device"];
    }

    constructor() {
      super();
      this._mapping = null;
      this._runtime = null;
      this._queue = [];
      this._loadingMapping = null;
    }

    get surfaceId() {
      return this.getAttribute("surface-id") || this.id || "dasa-surface";
    }

    set mapping(val) {
      this._mapping = val;
      if (this._runtime) this._runtime.setMapping(val);
    }

    get mapping() {
      return this._mapping;
    }

    connectedCallback() {
      if (!this._runtime && global.DasaA2UIRuntime) {
        this._runtime = global.DasaA2UIRuntime.createRuntime({
          container: this,
          mapping: this._mapping || {}
        });
      }
      var inlineScript = this.querySelector('script[type="application/json"]');
      if (inlineScript) {
        try {
          var parsed = JSON.parse(inlineScript.textContent || "[]");
          var list = Array.isArray(parsed) ? parsed : [parsed];
          inlineScript.remove();
          this.processMessages(list);
        } catch (e) {
          // Abaikan JSON inline yang tidak valid
        }
      }
    }

    attributeChangedCallback(name, oldVal, newVal) {
      if (oldVal === newVal) return;
      var surfaceEl = this.querySelector(".a2ui-surface");
      if (surfaceEl) {
        if (newVal) surfaceEl.setAttribute("data-" + name, newVal);
        else surfaceEl.removeAttribute("data-" + name);
      }
    }

    _ensureMapping() {
      if (this._mapping) return Promise.resolve(this._mapping);
      if (this._loadingMapping) return this._loadingMapping;
      var url = this.getAttribute("mapping-url") || "./a2ui/mapping.json";
      var self = this;
      this._loadingMapping = fetch(url)
        .then(function (r) { return r.json(); })
        .then(function (m) {
          self._mapping = m;
          if (self._runtime) self._runtime.setMapping(m);
          return m;
        });
      return this._loadingMapping;
    }

    processMessage(msg) {
      var self = this;
      return this._ensureMapping().then(function () {
        if (!self._runtime && global.DasaA2UIRuntime) {
          self._runtime = global.DasaA2UIRuntime.createRuntime({
            container: self,
            mapping: self._mapping || {}
          });
        }
        var res = self._runtime ? self._runtime.processMessage(msg, self) : null;
        var surfaceEl = self.querySelector(".a2ui-surface");
        if (surfaceEl) {
          ["palette", "theme", "device"].forEach(function (attr) {
            var v = self.getAttribute(attr);
            if (v) surfaceEl.setAttribute("data-" + attr, v);
          });
        }
        return res;
      });
    }

    processMessages(list) {
      var self = this;
      var chain = Promise.resolve();
      (list || []).forEach(function (m) {
        chain = chain.then(function () { return self.processMessage(m); });
      });
      return chain;
    }
  }

  global.customElements.define("dasa-a2ui-surface", DasaA2UISurfaceElement);
  global.DasaA2UISurfaceElement = DasaA2UISurfaceElement;
})(window);
