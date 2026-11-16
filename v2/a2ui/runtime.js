/**
 * Dasa A2UI v1.0 Protocol Runtime
 * Menangani siklus hidup pesan A2UI v1.0 (createSurface, updateComponents,
 * updateDataModel, deleteSurface), data binding JSON Pointer (@path),
 * pembaruan DOM inkremental, dan dispatch event a2ui:action.
 */
(function (global) {
  "use strict";

  var FORBIDDEN_KEYS = { "__proto__": true, "constructor": true, "prototype": true };

  function parsePointer(path) {
    if (!path || path === "/") return [];
    var clean = String(path);
    if (clean.charAt(0) === "/") clean = clean.slice(1);
    return clean.split("/").map(function (seg) {
      return seg.replace(/~1/g, "/").replace(/~0/g, "~");
    });
  }

  function getByPointer(model, path) {
    if (!path || path === "/") return model;
    var parts = parsePointer(path);
    var cur = model;
    for (var i = 0; i < parts.length; i++) {
      var key = parts[i];
      if (FORBIDDEN_KEYS[key] || cur === null || cur === undefined || typeof cur !== "object") {
        return undefined;
      }
      cur = cur[key];
    }
    return cur;
  }

  function setByPointer(model, path, value) {
    if (!path || path === "/") {
      if (value && typeof value === "object") {
        Object.keys(value).forEach(function (k) {
          if (!FORBIDDEN_KEYS[k]) model[k] = value[k];
        });
      }
      return model;
    }
    var parts = parsePointer(path);
    var cur = model;
    for (var i = 0; i < parts.length - 1; i++) {
      var key = parts[i];
      if (FORBIDDEN_KEYS[key]) return model;
      if (cur[key] === null || cur[key] === undefined || typeof cur[key] !== "object") {
        cur[key] = {};
      }
      cur = cur[key];
    }
    var last = parts[parts.length - 1];
    if (!FORBIDDEN_KEYS[last]) {
      cur[last] = value;
    }
    return model;
  }

  function extractPath(val) {
    if (!val || typeof val !== "object") return null;
    if (typeof val["@path"] === "string") return val["@path"];
    if (typeof val.path === "string") return val.path;
    return null;
  }

  function resolveValue(val, dataModel) {
    if (val === undefined || val === null) return val;
    if (typeof val === "object") {
      var ptr = extractPath(val);
      if (ptr !== null) {
        var resolved = getByPointer(dataModel, ptr);
        return resolved !== undefined ? resolved : "";
      }
      if (val["@call"] && global.DasaA2UIFunctions) {
        return global.DasaA2UIFunctions.evaluate(val, dataModel);
      }
      if (val.literalString !== undefined) return val.literalString;
      if (val.literalNumber !== undefined) return val.literalNumber;
      if (val.literalBoolean !== undefined) return val.literalBoolean;
    }
    return val;
  }

  function createRuntime(options) {
    var opts = options || {};
    var surfaces = {};
    var mapping = opts.mapping || {};

    function setMapping(nextMapping) {
      mapping = nextMapping || {};
    }

    function syncBoundNodes(surface) {
      if (!surface || !surface.surfaceEl) return;
      var bound = surface.surfaceEl.querySelectorAll("[data-a2ui-path]");
      for (var i = 0; i < bound.length; i++) {
        var node = bound[i];
        var path = node.getAttribute("data-a2ui-path");
        var val = getByPointer(surface.dataModel, path);
        if (val === undefined) continue;
        var bindProp = node.getAttribute("data-a2ui-bind") || "text";
        if (bindProp === "value") {
          if (node.type === "checkbox") {
            node.checked = Boolean(val);
          } else if (document.activeElement !== node && String(node.value) !== String(val)) {
            node.value = String(val);
          }
        } else {
          node.textContent = String(val);
        }
      }
      if (global.DasaA2UIFunctions && global.DasaA2UIFunctions.validateSurface) {
        global.DasaA2UIFunctions.validateSurface(surface);
      }
    }

    function renderSurfaceState(surface) {
      if (!surface || !surface.container || !global.DasaA2UIRenderer) return;
      var payload = {
        surfaceId: surface.surfaceId,
        theme: surface.theme,
        palette: surface.palette,
        device: surface.device,
        root: surface.root,
        components: surface.components,
        dataModel: surface.dataModel
      };
      surface.surfaceEl = global.DasaA2UIRenderer.renderSurface(
        surface.container,
        payload,
        mapping,
        {
          runtime: api,
          surface: surface
        }
      );
      syncBoundNodes(surface);
    }

    function normalizeComponents(raw) {
      var out = {};
      if (Array.isArray(raw)) {
        raw.forEach(function (item) {
          if (item && item.id) {
            out[item.id] = item;
          }
        });
      } else if (raw && typeof raw === "object") {
        Object.keys(raw).forEach(function (k) {
          out[k] = raw[k];
        });
      }
      return out;
    }

    function handleCreateSurface(msg, container) {
      var sid = msg.surfaceId || "default";
      var mount = container || opts.container || (opts.resolveContainer && opts.resolveContainer(sid));
      if (!mount) return null;

      var comps = normalizeComponents(msg.components);
      var surface = {
        surfaceId: sid,
        catalogId: msg.catalogId || "https://dasa.design/a2ui/v1_0/catalog.json",
        theme: msg.theme || null,
        palette: msg.palette || null,
        device: msg.device || null,
        root: msg.root || (comps.root ? "root" : Object.keys(comps)[0]),
        components: comps,
        dataModel: msg.dataModel ? JSON.parse(JSON.stringify(msg.dataModel)) : {},
        container: mount,
        surfaceEl: null
      };
      surfaces[sid] = surface;
      if (surface.root && Object.keys(surface.components).length > 0) {
        renderSurfaceState(surface);
      }
      return surface;
    }

    function handleUpdateComponents(msg) {
      var sid = msg.surfaceId || "default";
      var surface = surfaces[sid];
      if (!surface) return null;
      var incoming = normalizeComponents(msg.components);
      Object.keys(incoming).forEach(function (k) {
        surface.components[k] = incoming[k];
      });
      if (msg.root) surface.root = msg.root;
      if (!surface.root && surface.components.root) surface.root = "root";
      renderSurfaceState(surface);
      return surface;
    }

    function handleUpdateDataModel(msg) {
      var sid = msg.surfaceId || "default";
      var surface = surfaces[sid];
      if (!surface) return null;
      var val = msg.value !== undefined ? msg.value : msg.contents;
      setByPointer(surface.dataModel, msg.path || "/", val);
      syncBoundNodes(surface);
      return surface;
    }

    function handleDeleteSurface(msg) {
      var sid = msg.surfaceId || "default";
      var surface = surfaces[sid];
      if (!surface) return false;
      if (surface.container) surface.container.innerHTML = "";
      delete surfaces[sid];
      return true;
    }

    function updateInputBinding(surfaceId, path, value) {
      var surface = surfaces[surfaceId];
      if (!surface || !path) return;
      setByPointer(surface.dataModel, path, value);
      syncBoundNodes(surface);
    }

    function dispatchAction(surfaceId, componentId, action) {
      var surface = surfaces[surfaceId];
      var resolvedCtx = {};
      if (action && action.event && action.event.context && surface) {
        Object.keys(action.event.context).forEach(function (k) {
          resolvedCtx[k] = resolveValue(action.event.context[k], surface.dataModel);
        });
      }
      if (action && action.functionCall && global.DasaA2UIFunctions && surface) {
        global.DasaA2UIFunctions.evaluate(action.functionCall, surface.dataModel);
      }
      var target = (surface && surface.surfaceEl) || (surface && surface.container) || document;
      var evt = new CustomEvent("a2ui:action", {
        bubbles: true,
        detail: {
          surfaceId: surfaceId,
          componentId: componentId,
          action: action,
          context: resolvedCtx,
          dataModel: surface ? surface.dataModel : {}
        }
      });
      target.dispatchEvent(evt);
      return evt.detail;
    }

    function processMessage(msg, container) {
      if (!msg || typeof msg !== "object") return null;
      if (msg.createSurface) return handleCreateSurface(msg.createSurface, container);
      if (msg.updateComponents) return handleUpdateComponents(msg.updateComponents);
      if (msg.updateDataModel) return handleUpdateDataModel(msg.updateDataModel);
      if (msg.deleteSurface) return handleDeleteSurface(msg.deleteSurface);
      if (msg.type === "createSurface") return handleCreateSurface(msg, container);
      if (msg.type === "updateComponents") return handleUpdateComponents(msg);
      if (msg.type === "updateDataModel") return handleUpdateDataModel(msg);
      if (msg.type === "deleteSurface") return handleDeleteSurface(msg);
      return null;
    }

    function processMessages(list, container) {
      if (!Array.isArray(list)) return [];
      return list.map(function (m) { return processMessage(m, container); });
    }

    var api = {
      setMapping: setMapping,
      processMessage: processMessage,
      processMessages: processMessages,
      updateInputBinding: updateInputBinding,
      dispatchAction: dispatchAction,
      getSurface: function (sid) { return surfaces[sid] || null; },
      resolveValue: resolveValue,
      getByPointer: getByPointer,
      setByPointer: setByPointer
    };
    return api;
  }

  global.DasaA2UIRuntime = {
    createRuntime: createRuntime,
    getByPointer: getByPointer,
    setByPointer: setByPointer,
    extractPath: extractPath,
    resolveValue: resolveValue
  };
})(window);
