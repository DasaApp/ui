/**
 * Dasa A2UI v1.0 Reference Renderer
 * Merender payload JSON A2UI (Dasa Basic + Dasa Extensions) ke markup Dasa UI v2
 * berdasarkan konfigurasi deklaratif di v2/a2ui/mapping.json.
 */
(function (global) {
  "use strict";

  function el(tag, className, attrs) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (attrs[k] !== undefined && attrs[k] !== null && attrs[k] !== false) {
          node.setAttribute(k, attrs[k] === true ? "" : String(attrs[k]));
        }
      });
    }
    return node;
  }

  function extractPath(value) {
    if (!value || typeof value !== "object") return null;
    if (typeof value["@path"] === "string") return value["@path"];
    if (typeof value.path === "string") return value.path;
    return null;
  }

  var _activeCtx = null;

  function txt(value, ctx) {
    var c = ctx || _activeCtx;
    if (value === undefined || value === null) return "";
    if (typeof value === "object") {
      if (c && c.surface && global.DasaA2UIRuntime) {
        var resolved = global.DasaA2UIRuntime.resolveValue(value, c.surface.dataModel);
        return resolved === undefined || resolved === null ? "" : String(resolved);
      }
      if (value["@call"] && global.DasaA2UIFunctions) {
        var callVal = global.DasaA2UIFunctions.evaluate(value, c && c.surface ? c.surface.dataModel : {});
        return callVal === undefined || callVal === null ? "" : String(callVal);
      }
      if (value["@path"]) return String(value["@path"]);
      if (value.literalString !== undefined) return String(value.literalString);
      return JSON.stringify(value);
    }
    return String(value);
  }

  function attachBinding(node, propVal, bindType, ctx, compId) {
    if (compId) node.setAttribute("data-a2ui-id", compId);
    var path = extractPath(propVal);
    if (!path) return;
    node.setAttribute("data-a2ui-path", path);
    node.setAttribute("data-a2ui-bind", bindType || "text");
    if (bindType === "value" && ctx && ctx.runtime && ctx.surface) {
      var evtName = (node.type === "checkbox" || node.type === "radio") ? "change" : "input";
      node.addEventListener(evtName, function () {
        var nextVal = node.type === "checkbox" ? Boolean(node.checked) : node.value;
        ctx.runtime.updateInputBinding(ctx.surface.surfaceId, path, nextVal);
      });
    }
  }

  function applyWeight(node, spec, mapping) {
    if (!spec || spec.weight === undefined || !mapping.sharedProps) return;
    var cls = mapping.sharedProps.weight[String(spec.weight)];
    if (cls) node.classList.add(cls);
  }

  function resolveChildrenIds(childrenProp) {
    if (!childrenProp) return [];
    if (Array.isArray(childrenProp)) return childrenProp;
    if (Array.isArray(childrenProp.explicitList)) return childrenProp.explicitList;
    return [];
  }

  function renderNode(id, components, mapping, visited, ctx) {
    if (!id || !components[id] || visited[id]) {
      return document.createTextNode("");
    }
    visited[id] = true;
    var spec = components[id];
    var type = spec.component;
    var map = (mapping.components && mapping.components[type]) || {};
    var node;

    switch (type) {
      case "Text": {
        var tv = (map.variants && map.variants[spec.variant || "body"]) || { tag: "p", class: "text--body" };
        node = el(tv.tag, tv.class);
        node.textContent = txt(spec.text, ctx);
        attachBinding(node, spec.text, "text", ctx, id);
        break;
      }
      case "Image": {
        var fig = el(map.wrapperTag || "figure", map.wrapperClass || "media");
        fig.style.margin = "0";
        fig.style.maxWidth = "100%";
        if (spec.variant && map.props && map.props.variant && map.props.variant[spec.variant]) {
          fig.classList.add(map.props.variant[spec.variant]);
        }
        var img = el("img", map.baseClass || "media__img", {
          src: txt(spec.url),
          alt: txt(spec.description || "")
        });
        if (spec.fit && map.props && map.props.fit && map.props.fit[spec.fit]) {
          img.classList.add(map.props.fit[spec.fit]);
        }
        fig.appendChild(img);
        node = fig;
        break;
      }
      case "Icon": {
        var svgNS = "http://www.w3.org/2000/svg";
        node = document.createElementNS(svgNS, "svg");
        node.setAttribute("class", map.baseClass || "icon");
        node.setAttribute("aria-hidden", "true");
        var iconName = txt(spec.name);
        if (iconName && iconName.indexOf("icon-") !== 0) iconName = "icon-" + iconName;
        var use = document.createElementNS(svgNS, "use");
        use.setAttribute("href", (map.spritePath || "v2/icons.svg") + "#" + iconName);
        node.appendChild(use);
        break;
      }
      case "Video": {
        var vfig = el(map.wrapperTag || "figure", map.wrapperClass || "media aspect-16-9");
        vfig.style.margin = "0";
        vfig.style.maxWidth = "100%";
        var video = el("video", map.baseClass || "media__video", {
          src: txt(spec.url),
          poster: spec.posterUrl ? txt(spec.posterUrl) : undefined,
          controls: true,
          playsinline: true
        });
        vfig.appendChild(video);
        node = vfig;
        break;
      }
      case "AudioPlayer": {
        node = el("div", map.baseClass || "audio-player");
        if (spec.description) {
          var cap = el("p", "text--caption");
          cap.textContent = txt(spec.description);
          node.appendChild(cap);
        }
        node.appendChild(el("audio", "", { src: txt(spec.url), controls: true }));
        break;
      }
      case "Row":
      case "Column": {
        node = el("div", map.baseClass || (type === "Row" ? "cluster" : "stack"));
        if (spec.justify && map.props && map.props.justify && map.props.justify[spec.justify]) {
          node.classList.add(map.props.justify[spec.justify]);
        }
        if (spec.align && map.props && map.props.align && map.props.align[spec.align]) {
          node.classList.add(map.props.align[spec.align]);
        }
        resolveChildrenIds(spec.children).forEach(function (cid) {
          node.appendChild(renderNode(cid, components, mapping, visited));
        });
        break;
      }
      case "List": {
        node = el("div", map.baseClass || "list");
        if (spec.direction && map.props && map.props.direction && map.props.direction[spec.direction]) {
          node.classList.add(map.props.direction[spec.direction]);
        }
        if (spec.align && map.props && map.props.align && map.props.align[spec.align]) {
          node.classList.add(map.props.align[spec.align]);
        }
        resolveChildrenIds(spec.children).forEach(function (cid) {
          var item = el("div", "list__item");
          item.appendChild(renderNode(cid, components, mapping, visited));
          node.appendChild(item);
        });
        break;
      }
      case "Card": {
        node = el("article", map.baseClass || "card");
        var body = el("div", map.bodyClass || "card__body");
        if (spec.child) body.appendChild(renderNode(spec.child, components, mapping, visited));
        node.appendChild(body);
        break;
      }
      case "Tabs": {
        node = el("div", map.baseClass || "tabs-group");
        var nav = el("div", map.navClass || "tabs", { role: "tablist" });
        var panelsWrap = el("div", "");
        (spec.tabs || []).forEach(function (tab, idx) {
          var pid = id + "-panel-" + idx;
          var btn = el("button", (map.tabClass || "tabs__link") + (idx === 0 ? " " + (map.activeTabClass || "tabs__link--active") : ""), {
            type: "button",
            role: "tab",
            "aria-selected": idx === 0 ? "true" : "false",
            "aria-controls": pid
          });
          btn.textContent = txt(tab.title);
          nav.appendChild(btn);

          var panel = el("div", map.panelClass || "tabs__panel", {
            id: pid,
            role: "tabpanel",
            hidden: idx === 0 ? undefined : true
          });
          if (tab.child) panel.appendChild(renderNode(tab.child, components, mapping, visited));
          panelsWrap.appendChild(panel);
        });
        node.appendChild(nav);
        node.appendChild(panelsWrap);
        break;
      }
      case "Modal": {
        node = el("div", "");
        var modalId = "a2ui-modal-" + id;
        if (spec.trigger) {
          var trig = renderNode(spec.trigger, components, mapping, visited);
          if (trig.setAttribute) trig.setAttribute("data-modal-open", modalId);
          node.appendChild(trig);
        }
        var dlg = el("dialog", map.baseClass || "modal", { id: modalId });
        var mbody = el("div", map.bodyClass || "modal__body");
        if (spec.content) mbody.appendChild(renderNode(spec.content, components, mapping, visited));
        var mfoot = el("div", map.footerClass || "modal__footer");
        var closeBtn = el("button", "btn btn--secondary", { type: "button", "data-modal-close": true });
        closeBtn.textContent = "Tutup";
        mfoot.appendChild(closeBtn);
        dlg.appendChild(mbody);
        dlg.appendChild(mfoot);
        node.appendChild(dlg);
        break;
      }
      case "Divider": {
        var cls = (spec.axis === "vertical") ? "divider divider--vertical" : "divider";
        node = el(spec.axis === "vertical" ? "div" : "hr", cls);
        break;
      }
      case "Button": {
        var bcls = (map.variants && map.variants[spec.variant || "default"]) || "btn btn--secondary";
        node = el("button", bcls, { type: "button" });
        if (spec.child) {
          var childSpec = components[spec.child];
          if (childSpec && childSpec.component === "Text") {
            var btnSpan = el("span", "");
            btnSpan.textContent = txt(childSpec.text);
            attachBinding(btnSpan, childSpec.text, "text", _activeCtx, spec.child);
            node.appendChild(btnSpan);
          } else {
            node.appendChild(renderNode(spec.child, components, mapping, visited));
          }
        }
        if (spec.action) {
          (function (btnCtx, actionSpec, compId) {
            node.addEventListener("click", function () {
              if (btnCtx && btnCtx.runtime && btnCtx.surface) {
                btnCtx.runtime.dispatchAction(btnCtx.surface.surfaceId, compId, actionSpec);
              } else {
                node.dispatchEvent(new CustomEvent("a2ui:action", {
                  bubbles: true,
                  detail: { componentId: compId, action: actionSpec }
                }));
              }
            });
          })(_activeCtx, spec.action, id);
        }
        break;
      }
      case "TextField": {
        node = el("div", map.baseClass || "field");
        node.setAttribute("data-a2ui-id", id);
        var tfId = "a2ui-tf-" + id;
        var lbl = el("label", map.labelClass || "field__label", { for: tfId });
        lbl.textContent = txt(spec.label);
        var tvSpec = (map.variants && map.variants[spec.variant || "shortText"]) || { tag: "input", type: "text", class: "field__input" };
        var tfVal = spec.value !== undefined ? txt(spec.value) : "";
        var ctrl = el(tvSpec.tag, tvSpec.class, {
          id: tfId,
          type: tvSpec.tag === "input" ? tvSpec.type : undefined,
          placeholder: spec.placeholder ? txt(spec.placeholder) : undefined,
          value: tvSpec.tag === "input" && spec.value !== undefined ? tfVal : undefined
        });
        if (tvSpec.tag === "textarea" && spec.value !== undefined) ctrl.value = tfVal;
        attachBinding(ctrl, spec.value, "value", _activeCtx, id);
        node.appendChild(lbl);
        node.appendChild(ctrl);
        break;
      }
      case "CheckBox": {
        node = el("label", map.baseClass || "field__checkbox");
        var cbVal = _activeCtx && _activeCtx.surface && global.DasaA2UIRuntime
          ? Boolean(global.DasaA2UIRuntime.resolveValue(spec.value, _activeCtx.surface.dataModel))
          : spec.value === true;
        var cb = el("input", "", { type: "checkbox", checked: cbVal ? true : undefined });
        attachBinding(cb, spec.value, "value", _activeCtx, id);
        var sp = el("span", "");
        sp.textContent = txt(spec.label);
        node.appendChild(cb);
        node.appendChild(sp);
        break;
      }
      case "ChoicePicker": {
        node = el("fieldset", map.baseClass || "field");
        var leg = el("legend", map.legendClass || "field__label");
        leg.textContent = txt(spec.label);
        node.appendChild(leg);
        var styleKey = spec.displayStyle || "checkbox";
        var wrapCls = (map.displayStyles && map.displayStyles[styleKey]) || "choice-cards";
        var wrap = el("div", wrapCls);
        var inputType = spec.variant === "multipleSelection" ? "checkbox" : "radio";
        var selected = Array.isArray(spec.value) ? spec.value : [];
        (spec.options || []).forEach(function (opt) {
          var olbl = el("label", "");
          var oinp = el("input", "", {
            type: inputType,
            name: "a2ui-cp-" + id,
            value: opt.value,
            checked: selected.indexOf(opt.value) !== -1 ? true : undefined
          });
          var osp = el("span", "");
          osp.textContent = txt(opt.label);
          olbl.appendChild(oinp);
          olbl.appendChild(osp);
          wrap.appendChild(olbl);
        });
        node.appendChild(wrap);
        break;
      }
      case "Slider": {
        node = el("div", map.baseClass || "field");
        var sId = "a2ui-sl-" + id;
        var slbl = el("label", map.labelClass || "field__label", { for: sId });
        slbl.textContent = txt(spec.label);
        var rng = el("input", map.inputClass || "slider", {
          id: sId,
          type: "range",
          min: spec.min !== undefined ? spec.min : 0,
          max: spec.max !== undefined ? spec.max : 100,
          step: spec.steps !== undefined ? spec.steps : 1,
          value: spec.value !== undefined ? txt(spec.value) : 50
        });
        node.appendChild(slbl);
        node.appendChild(rng);
        break;
      }
      case "DateTimeInput": {
        node = el("div", map.baseClass || "field");
        var dId = "a2ui-dt-" + id;
        var dlbl = el("label", map.labelClass || "field__label", { for: dId });
        dlbl.textContent = txt(spec.label || "Tanggal & Waktu");
        var dtType = "date";
        if (spec.enableDate && spec.enableTime) dtType = "datetime-local";
        else if (!spec.enableDate && spec.enableTime) dtType = "time";
        var dinp = el("input", map.inputClass || "field__input", {
          id: dId,
          type: dtType,
          value: spec.value ? txt(spec.value) : undefined
        });
        node.appendChild(dlbl);
        node.appendChild(dinp);
        break;
      }
      case "Navbar": {
        node = el("header", map.baseClass || "navbar");
        var brand = el("span", map.brandClass || "navbar__brand");
        brand.textContent = txt(spec.brand);
        node.appendChild(brand);
        var links = el("nav", map.linksClass || "navbar__links");
        (spec.links || []).forEach(function (lk) {
          var a = el("a", "", { href: "#a2ui-nav" });
          a.textContent = txt(lk.label);
          links.appendChild(a);
        });
        node.appendChild(links);
        break;
      }
      case "Sidebar": {
        node = el("aside", map.baseClass || "sidebar");
        if (spec.brand) {
          var sb = el("div", map.brandClass || "sidebar__brand");
          sb.textContent = txt(spec.brand);
          node.appendChild(sb);
        }
        (spec.sections || []).forEach(function (sec) {
          if (sec.title) {
            var st = el("p", map.titleClass || "sidebar__title");
            st.textContent = txt(sec.title);
            node.appendChild(st);
          }
          var snav = el("nav", map.navClass || "sidebar__nav");
          var ul = el("ul", "");
          (sec.items || []).forEach(function (it) {
            var li = el("li", "");
            var a = el("a", it.active ? "is-active" : "", { href: "#a2ui-sb" });
            a.textContent = txt(it.label);
            li.appendChild(a);
            ul.appendChild(li);
          });
          snav.appendChild(ul);
          node.appendChild(snav);
        });
        break;
      }
      case "AppShell": {
        node = el("div", spec.contained ? "app-shell app-shell--contained" : "app-shell");
        var chkId = "a2ui-sb-toggle-" + id;
        node.appendChild(el("input", "sidebar-toggle-input", { type: "checkbox", id: chkId }));
        var topbar = el("div", "app-topbar");
        var tgl = el("label", "sidebar-toggle", { for: chkId, "aria-label": "Menu" });
        var ttl = el("strong", "");
        ttl.textContent = txt(spec.title || "AppShell");
        topbar.appendChild(tgl);
        topbar.appendChild(ttl);
        node.appendChild(topbar);
        if (spec.sidebar) node.appendChild(renderNode(spec.sidebar, components, mapping, visited));
        var main = el("main", "app-main");
        if (spec.content) main.appendChild(renderNode(spec.content, components, mapping, visited));
        node.appendChild(main);
        break;
      }
      case "Accordion": {
        node = el("div", map.baseClass || "accordion");
        (spec.items || []).forEach(function (it) {
          var det = el("details", "", { open: it.open ? true : undefined });
          var sum = el("summary", "");
          sum.textContent = txt(it.title);
          det.appendChild(sum);
          if (it.content) {
            var accBody = el("div", "accordion__body");
            accBody.appendChild(renderNode(it.content, components, mapping, visited));
            det.appendChild(accBody);
          }
          node.appendChild(det);
        });
        break;
      }
      case "Dropdown": {
        node = el("details", map.baseClass || "dropdown");
        if (spec.align === "end") node.classList.add(map.alignEndClass || "dropdown--end");
        var dsum = el("summary", map.summaryClass || "btn btn--secondary");
        dsum.textContent = txt(spec.label);
        var menu = el("div", map.menuClass || "dropdown__menu");
        (spec.items || []).forEach(function (it) {
          var mb = el("button", "", { type: "button" });
          mb.textContent = txt(it.label);
          mb.addEventListener("click", function () {
            node.removeAttribute("open");
          });
          menu.appendChild(mb);
        });
        node.appendChild(dsum);
        node.appendChild(menu);
        break;
      }
      case "Avatar": {
        var acls = (map.sizes && map.sizes[spec.size || "md"]) || "avatar";
        node = el("div", acls);
        if (spec.url) {
          node.appendChild(el("img", "", { src: txt(spec.url), alt: txt(spec.name) }));
        } else {
          node.textContent = txt(spec.name).slice(0, 2).toUpperCase();
        }
        break;
      }
      case "Badge": {
        var bgcls = (map.variants && map.variants[spec.variant || "primary"]) || "badge badge--primary";
        node = el("span", bgcls);
        node.textContent = txt(spec.text);
        break;
      }
      case "Alert":
      case "Toast": {
        var alcls = "alert alert--" + (spec.variant || "info") + (spec.dismissible ? " alert--dismissible" : "");
        var box = el("div", alcls, { role: "status" });
        box.appendChild(el("span", "alert__dot", { "aria-hidden": "true" }));
        var inner = el("div", "");
        if (spec.title) {
          var at = el("div", "alert__title");
          at.textContent = txt(spec.title);
          inner.appendChild(at);
        }
        var ap = el("p", "");
        ap.textContent = txt(spec.message);
        inner.appendChild(ap);
        box.appendChild(inner);
        if (type === "Toast") {
          node = el("div", "toast-region", { "data-position": spec.position || "bottom-right", style: "position:static;" });
          node.appendChild(box);
        } else {
          node = box;
        }
        break;
      }
      case "EmptyState": {
        node = el("div", map.baseClass || "empty-state");
        var et = el("div", map.titleClass || "empty-state__title");
        et.textContent = txt(spec.title);
        node.appendChild(et);
        if (spec.description) {
          var ep = el("p", "");
          ep.textContent = txt(spec.description);
          node.appendChild(ep);
        }
        if (spec.action) node.appendChild(renderNode(spec.action, components, mapping, visited));
        break;
      }
      case "Skeleton": {
        var skcls = (map.variants && map.variants[spec.variant || "text"]) || "skeleton skeleton--text";
        node = el("div", skcls, { "aria-hidden": "true" });
        break;
      }
      case "Stat": {
        node = el("div", map.baseClass || "stat");
        var sv = el("div", map.valueClass || "stat__value");
        sv.textContent = txt(spec.value);
        var sl = el("div", map.labelClass || "stat__label");
        sl.textContent = txt(spec.label);
        node.appendChild(sv);
        node.appendChild(sl);
        break;
      }
      case "Table": {
        node = el("div", (map.wrapperClass || "table-wrap") + (spec.stickyHeader ? " table-wrap--sticky" : ""), { tabindex: "0" });
        var tbl = el("table", map.baseClass || "table");
        var thead = el("thead", "");
        var htr = el("tr", "");
        (spec.columns || []).forEach(function (col) {
          var th = el("th", "");
          th.textContent = txt(col.label);
          htr.appendChild(th);
        });
        thead.appendChild(htr);
        tbl.appendChild(thead);
        var tbody = el("tbody", "");
        (spec.rows || []).forEach(function (row) {
          var tr = el("tr", "");
          (spec.columns || []).forEach(function (col) {
            var td = el("td", "");
            td.textContent = txt(row[col.key]);
            tr.appendChild(td);
          });
          tbody.appendChild(tr);
        });
        tbl.appendChild(tbody);
        node.appendChild(tbl);
        break;
      }
      case "Pagination": {
        node = el("nav", map.baseClass || "pagination", { "aria-label": "Paginasi" });
        for (var p = 1; p <= (spec.totalPages || 1); p++) {
          var pbtn = el("button", "pagination__item" + (p === spec.currentPage ? " pagination__item--active" : ""), { type: "button" });
          pbtn.textContent = String(p);
          node.appendChild(pbtn);
        }
        break;
      }
      case "Breadcrumb": {
        node = el("nav", "", { "aria-label": "Breadcrumb" });
        var ol = el("ol", map.listClass || "breadcrumb");
        (spec.items || []).forEach(function (it, idx) {
          var li = el("li", "");
          if (idx === spec.items.length - 1) {
            li.setAttribute("aria-current", "page");
            li.textContent = txt(it.label);
          } else {
            var a = el("a", "", { href: "#a2ui-bc" });
            a.textContent = txt(it.label);
            li.appendChild(a);
          }
          ol.appendChild(li);
        });
        node.appendChild(ol);
        break;
      }
      case "Tooltip": {
        node = el("span", map.baseClass || "tooltip", { "data-tooltip": txt(spec.text) });
        if (spec.child) node.appendChild(renderNode(spec.child, components, mapping, visited));
        break;
      }
      case "Fieldset": {
        var fcls = (map.variants && map.variants[spec.variant || "default"]) || "fieldset";
        node = el("fieldset", fcls, { disabled: spec.disabled ? true : undefined });
        var fleg = el("legend", "");
        fleg.textContent = txt(spec.legend);
        node.appendChild(fleg);
        if (spec.hint) {
          var fh = el("p", "fieldset__hint");
          fh.textContent = txt(spec.hint);
          node.appendChild(fh);
        }
        resolveChildrenIds(spec.children).forEach(function (cid) {
          node.appendChild(renderNode(cid, components, mapping, visited));
        });
        break;
      }
      case "Switch": {
        node = el("label", map.baseClass || "switch");
        var sw = el("input", "", {
          type: "checkbox",
          role: "switch",
          checked: spec.value === true ? true : undefined,
          disabled: spec.disabled ? true : undefined
        });
        var swsp = el("span", "");
        swsp.textContent = txt(spec.label);
        node.appendChild(sw);
        node.appendChild(swsp);
        break;
      }
      default: {
        node = el("div", "text--caption");
        node.textContent = "[" + type + "]";
      }
    }

    applyWeight(node, spec, mapping);
    return node;
  }

  function renderSurface(container, payload, mapping, ctx) {
    container.innerHTML = "";
    var surface = el("div", "a2ui-surface");
    if (payload.palette) surface.setAttribute("data-palette", payload.palette);
    if (payload.theme) surface.setAttribute("data-theme", payload.theme);
    if (payload.device) surface.setAttribute("data-device", payload.device);

    _activeCtx = ctx || { surface: { surfaceId: payload.surfaceId || "default", dataModel: payload.dataModel || {} } };
    try {
      var rendered = renderNode(payload.root, payload.components || {}, mapping || {}, {}, _activeCtx);
      surface.appendChild(rendered);
    } finally {
      _activeCtx = null;
    }
    container.appendChild(surface);

    if (global.DasaUI) {
      if (global.DasaUI.initTabs) global.DasaUI.initTabs(surface);
      if (global.DasaUI.initModals) global.DasaUI.initModals(surface);
      if (global.DasaUI.initDropdowns) global.DasaUI.initDropdowns(surface);
      if (global.DasaUI.initAlerts) global.DasaUI.initAlerts(surface);
    }
    return surface;
  }

  global.DasaA2UIRenderer = {
    renderSurface: renderSurface
  };
})(window);
