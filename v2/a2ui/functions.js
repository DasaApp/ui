/**
 * Dasa A2UI v1.0 Standard Functions Evaluator & Client-Side Validation
 * Mengimplementasikan 14 fungsi standar A2UI v1.0 secara aman (tanpa eval)
 * serta validasi aturan `checks` dengan kelas .field--error & .field__error.
 */
(function (global) {
  "use strict";

  function resolveArg(val, dataModel, fallbackValue) {
    if (val === undefined && fallbackValue !== undefined) return fallbackValue;
    if (val && typeof val === "object") {
      if (val["@call"]) return evaluate(val, dataModel, fallbackValue);
      if (val.call) return evaluate(val, dataModel, fallbackValue);
      if (global.DasaA2UIRuntime) return global.DasaA2UIRuntime.resolveValue(val, dataModel);
    }
    return val;
  }

  var FUNCTIONS = {
    required: function (args, dm, cur) {
      var v = resolveArg(args.value, dm, cur);
      if (Array.isArray(v)) return v.length > 0;
      if (typeof v === "boolean") return v === true;
      return v !== undefined && v !== null && String(v).trim().length > 0;
    },
    regex: function (args, dm, cur) {
      var v = resolveArg(args.value, dm, cur);
      var pattern = resolveArg(args.pattern, dm, "");
      try {
        return new RegExp(String(pattern)).test(String(v || ""));
      } catch (e) {
        return false;
      }
    },
    length: function (args, dm, cur) {
      var v = resolveArg(args.value, dm, cur);
      var len = Array.isArray(v) ? v.length : String(v || "").length;
      if (args.min !== undefined && len < Number(args.min)) return false;
      if (args.max !== undefined && len > Number(args.max)) return false;
      return true;
    },
    numeric: function (args, dm, cur) {
      var v = resolveArg(args.value, dm, cur);
      if (v === "" || v === null || v === undefined) return false;
      var num = Number(v);
      if (Number.isNaN(num) || !Number.isFinite(num)) return false;
      if (args.min !== undefined && num < Number(args.min)) return false;
      if (args.max !== undefined && num > Number(args.max)) return false;
      return true;
    },
    email: function (args, dm, cur) {
      var v = String(resolveArg(args.value, dm, cur) || "").trim();
      return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);
    },
    formatString: function (args, dm) {
      var tpl = String(resolveArg(args.value, dm, ""));
      return tpl.replace(/\$\{([^}]+)\}/g, function (_, expr) {
        var path = expr.trim();
        if (path.charAt(0) === "/" && global.DasaA2UIRuntime) {
          var val = global.DasaA2UIRuntime.getByPointer(dm, path);
          return val !== undefined ? String(val) : "";
        }
        return args[path] !== undefined ? String(resolveArg(args[path], dm)) : "";
      });
    },
    formatNumber: function (args, dm) {
      var num = Number(resolveArg(args.value, dm, 0));
      var decimals = args.decimals !== undefined ? Number(args.decimals) : undefined;
      var opts = {};
      if (decimals !== undefined) {
        opts.minimumFractionDigits = decimals;
        opts.maximumFractionDigits = decimals;
      }
      if (args.grouping === false) opts.useGrouping = false;
      return new Intl.NumberFormat(args.locale || "id-ID", opts).format(num);
    },
    formatCurrency: function (args, dm) {
      var num = Number(resolveArg(args.value, dm, 0));
      var currency = args.currency || "IDR";
      var decimals = args.decimals !== undefined ? Number(args.decimals) : (currency === "IDR" ? 0 : 2);
      return new Intl.NumberFormat(args.locale || "id-ID", {
        style: "currency",
        currency: currency,
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
      }).format(num);
    },
    formatDate: function (args, dm) {
      var raw = resolveArg(args.value, dm, "");
      var date = new Date(raw);
      if (Number.isNaN(date.getTime())) return String(raw || "");
      var style = args.format || "medium";
      var dateStyle = (style === "short" || style === "medium" || style === "long" || style === "full") ? style : "medium";
      return new Intl.DateTimeFormat(args.locale || "id-ID", { dateStyle: dateStyle }).format(date);
    },
    pluralize: function (args, dm) {
      var count = Number(resolveArg(args.value, dm, 0));
      if (count === 0 && args.zero !== undefined) return String(resolveArg(args.zero, dm));
      if (count === 1 && args.one !== undefined) return String(resolveArg(args.one, dm));
      return String(resolveArg(args.other !== undefined ? args.other : "", dm));
    },
    openUrl: function (args, dm) {
      var url = String(resolveArg(args.url, dm, "")).trim();
      if (!/^https?:\/\//i.test(url)) return false;
      if (global.open) global.open(url, "_blank", "noopener,noreferrer");
      return true;
    },
    and: function (args, dm, cur) {
      var list = Array.isArray(args.values) ? args.values : [];
      return list.every(function (item) { return Boolean(resolveArg(item, dm, cur)); });
    },
    or: function (args, dm, cur) {
      var list = Array.isArray(args.values) ? args.values : [];
      return list.some(function (item) { return Boolean(resolveArg(item, dm, cur)); });
    },
    not: function (args, dm, cur) {
      return !Boolean(resolveArg(args.value, dm, cur));
    }
  };

  function evaluate(callSpec, dataModel, fallbackValue) {
    if (!callSpec || typeof callSpec !== "object") return callSpec;
    var fnName = callSpec["@call"] || callSpec.call;
    var args = callSpec.args || {};
    var fn = FUNCTIONS[fnName];
    if (!fn) return undefined;
    return fn(args, dataModel || {}, fallbackValue);
  }

  function readNodeValue(fieldNode) {
    var ctrl = fieldNode.querySelector("input, textarea, select");
    if (!ctrl) return "";
    if (ctrl.type === "checkbox") return Boolean(ctrl.checked);
    return ctrl.value;
  }

  function validateComponent(fieldNode, spec, dataModel) {
    if (!fieldNode || !spec || !Array.isArray(spec.checks) || spec.checks.length === 0) {
      return { valid: true, errors: [] };
    }
    var curVal = readNodeValue(fieldNode);
    var errors = [];
    spec.checks.forEach(function (chk) {
      if (!chk || !chk.condition) return;
      var ok = Boolean(evaluate(chk.condition, dataModel, curVal));
      if (!ok) errors.push(chk.message || "Input tidak valid.");
    });

    var ctrl = fieldNode.querySelector("input, textarea, select");
    var existingErr = fieldNode.querySelector(".field__error");
    if (errors.length > 0) {
      fieldNode.classList.add("field--error");
      if (ctrl) ctrl.setAttribute("aria-invalid", "true");
      if (!existingErr) {
        existingErr = document.createElement("p");
        existingErr.className = "field__error";
        fieldNode.appendChild(existingErr);
      }
      existingErr.textContent = errors[0];
    } else {
      fieldNode.classList.remove("field--error");
      if (ctrl) ctrl.removeAttribute("aria-invalid");
      if (existingErr) existingErr.remove();
    }
    return { valid: errors.length === 0, errors: errors };
  }

  function validateSurface(surface) {
    if (!surface || !surface.surfaceEl || !surface.components) return true;
    var allValid = true;
    Object.keys(surface.components).forEach(function (cid) {
      var spec = surface.components[cid];
      if (!spec || !Array.isArray(spec.checks) || spec.checks.length === 0) return;
      var node = surface.surfaceEl.querySelector('[data-a2ui-id="' + cid + '"]');
      if (!node) return;
      var res = validateComponent(node, spec, surface.dataModel);
      if (!res.valid) allValid = false;
    });
    return allValid;
  }

  global.DasaA2UIFunctions = {
    FUNCTIONS: Object.keys(FUNCTIONS),
    evaluate: evaluate,
    validateComponent: validateComponent,
    validateSurface: validateSurface
  };
})(window);
