(function () {
  "use strict";

  var THEME_KEY = "bloodbank:theme";
  var THEME_COLORS = { dark: "#0A0A0A", light: "#FAF8F6" };

  var APP_ICONS = {
    bloodcast: "./icons/bloodcast.png",
    shinku: "./icons/shinku.png"
  };

  var APP_BANNERS = {
    clot: "./icons/clot-logo.svg"
  };

  var effectsStage = null;
  var themeRocker = null;
  var transfuseRig = null;
  var activeVial = null;
  var sealStatusTimer = 0;

  function disposeActiveVial() {
    if (activeVial) { activeVial.dispose(); activeVial = null; }
  }

  var EFFECTS_DECK = {
    pure: {
      fnLabel: "search_apps",
      caps: { pure: true, env: false, fs: false, stdio: false, fault: false },
      caption: "pkg/core/search.blood (zero host authority)",
      raw: "pub fn search_apps(apps: Vec<AppEntry>, query: SearchQuery) -> Vec<SearchResult>",
      lines: [
        [["tk-k", "pub fn"], ["", " "], ["tk-f", "search_apps"], ["tk-p", "("], ["", "apps, query"], ["tk-p", ") -> "], ["tk-t", "Vec<SearchResult>"], ["tk-p", " {"]],
        [["tk-c", "    // Pure: no needs { ... } clause"]],
        [["", "    hits.sort_by "], ["tk-p", "{"], ["", " a, b => "], ["tk-k", "if"], ["", " a.score > b.score "], ["tk-p", "{"], ["", " .Less "], ["tk-p", "}"], ["", " "], ["tk-k", "else"], ["", " "], ["tk-p", "{"], ["", " .Greater "], ["tk-p", "} }"]],
        [["tk-p", "}"]]
      ]
    },
    json: {
      fnLabel: "decode_apps_json",
      caps: { pure: true, env: false, fs: false, stdio: false, fault: false },
      caption: "pkg/core/catalog_json.blood (pure parser)",
      raw: "pub fn decode_apps_json(bytes: [u8]) -> Vec<AppEntry> fails { std.json.Bad }",
      lines: [
        [["tk-k", "pub fn"], ["", " "], ["tk-f", "decode_apps_json"], ["tk-p", "("], ["", "bytes: "], ["tk-t", "[u8]"], ["tk-p", ") "], ["tk-k", "fails"], ["", " "], ["tk-p", "{"], ["", " std.json."], ["tk-t", "Bad"], ["", " "], ["tk-p", "} {"]],
        [["", "    "], ["tk-k", "let"], ["", " items = std.json."], ["tk-t", "Cursor"], ["", "."], ["tk-f", "new"], ["tk-p", "("], ["", "bytes"], ["tk-p", ")."], ["tk-f", "field"], ["tk-p", "("], ["tk-s", "\"items\""], ["tk-p", ")?"]],
        [["tk-p", "}"]]
      ]
    },
    cli: {
      fnLabel: "cmd_transfuse",
      caps: { pure: false, env: true, fs: true, stdio: true, fault: false },
      caption: "apps/bloodbank/main.blood (local scan only)",
      raw: "priv fn cmd_transfuse() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio }",
      lines: [
        [["tk-k", "priv fn"], ["", " "], ["tk-f", "cmd_transfuse"], ["tk-p", "() "], ["tk-k", "needs"], ["", " "], ["tk-p", "{"], ["", " "], ["tk-t", "Env"], ["tk-p", ", "], ["tk-t", "Fs"], ["tk-p", ", "], ["tk-t", "Stdio"], ["", " "], ["tk-p", "} {"]],
        [["", "    "], ["tk-k", "let"], ["", " raw = std.sys."], ["tk-t", "Fs"], ["", "."], ["tk-f", "read_regular_bounded"], ["tk-p", "("], ["", "path, "], ["tk-n", "8388608"], ["tk-p", ")?"]],
        [["tk-p", "}"]]
      ]
    },
    guard: {
      fnLabel: "install (blocked)",
      caps: { pure: false, env: false, fs: false, stdio: true, fault: true },
      caption: "Refuses unverified remote downloads (exit 1)",
      raw: "\"install\" => { write_line(\"Refusing unverified remote install.\")?; 1 }",
      lines: [
        [["tk-s", "\"install\""], ["", " => "], ["tk-p", "{"]],
        [["", "    "], ["tk-f", "write_line"], ["tk-p", "("], ["tk-s", "\"Refusing unverified remote install.\""], ["tk-p", ")?"]],
        [["", "    "], ["tk-n", "1"]],
        [["tk-p", "}"]]
      ]
    }
  };

  var SIM_PRESETS = {
    unix: ["grep", "fd", "cat", "du", "awk", "sed", "diff"],
    rust: ["grep", "fd", "fzf", "tokei", "jq", "just"],
    "data-ai": ["jq", "qsv", "sqlite3", "playwright", "llama-cpp"],
    clear: []
  };

  var REDUCED_MOTION = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var dropdownRegistry = {};

  var PLATFORM_LIST = [
    ["linux", "Linux"],
    ["windows", "Windows"],
    ["macos", "macOS"],
    ["android", "Android"],
    ["ios", "iOS"]
  ];

  /* Pure monochrome 16x16 currentColor icons (strict CSP safe, zero external requests). */
  var OS_ICON_PATHS = {
    linux: [
      "M8 1.5c-1.5 0-2.5 1.2-2.5 2.9 0 1-.2 1.7-.9 2.7-.8 1.2-1.4 2.5-1.1 3.9.2.9.9 1.6 1.7 1.8-.3.3-.6.6-.5 1 .1.5.8.7 1.7.7.6 0 1.1-.1 1.6-.4.5.3 1 .4 1.6.4.9 0 1.6-.2 1.7-.7.1-.4-.2-.7-.5-1 .8-.2 1.5-.9 1.7-1.8.3-1.4-.3-2.7-1.1-3.9-.7-1-.9-1.7-.9-2.7C10.5 2.7 9.5 1.5 8 1.5Zm-.8 2.6a.45.45 0 1 1 0 .9.45.45 0 0 1 0-.9Zm1.6 0a.45.45 0 1 1 0 .9.45.45 0 0 1 0-.9ZM8 5.2c.5 0 1 .2 1 .5s-.5.5-1 .5-1-.2-1-.5.5-.5 1-.5Zm0 1.9c1.1 0 2 1.3 2 3.1 0 1.5-.8 2.6-2 2.6s-2-1.1-2-2.6c0-1.8.9-3.1 2-3.1Z"
    ],
    windows: [
      "M1.5 2.8 7.3 2v5.4H1.5V2.8Zm6.6-.9L14.5 1v6.4H8.1V1.9ZM1.5 8.2h5.8v5.4l-5.8-.8V8.2Zm6.6 0h6.4v6.4l-6.4-.9V8.2Z"
    ],
    macos: [
      "M10.7 1.5c.1 1-.3 1.9-.9 2.5-.6.7-1.5 1.2-2.4 1.1-.1-1 .3-1.9.9-2.5.6-.6 1.6-1.1 2.4-1.1ZM12.8 11.4c-.3.7-.7 1.4-1.2 2-.6.8-1.2 1.5-2.1 1.5-.8 0-1.1-.5-2.1-.5s-1.3.5-2.1.5c-.9 0-1.5-.8-2.1-1.6-1.2-1.7-1.8-4.7-.7-6.6.6-1 1.6-1.6 2.7-1.6.8 0 1.6.5 2.1.5.5 0 1.5-.6 2.5-.5.4 0 1.6.2 2.4 1.3-.1.1-1.4.8-1.4 2.5 0 2 1.7 2.6 2 2.5Z"
    ],
    android: [
      "M4.7 3.2 3.6 1.5a.4.4 0 0 1 .7-.4l1.1 1.7a5 5 0 0 1 5.2 0l1.1-1.7a.4.4 0 1 1 .7.4l-1.1 1.7A4.6 4.6 0 0 1 13.5 7h-11a4.6 4.6 0 0 1 2.2-3.8ZM6 4.7a.55.55 0 1 0 0 1.1.55.55 0 0 0 0-1.1Zm4 0a.55.55 0 1 0 0 1.1.55.55 0 0 0 0-1.1ZM2.5 7.9h11v4.2a1.4 1.4 0 0 1-1.4 1.4H11V15a.8.8 0 0 1-1.6 0v-1.5H6.6V15A.8.8 0 0 1 5 15v-1.5H3.9a1.4 1.4 0 0 1-1.4-1.4V7.9Z"
    ],
    ios: [
      "M4.8 1.5h6.4a1.7 1.7 0 0 1 1.7 1.7v9.6a1.7 1.7 0 0 1-1.7 1.7H4.8a1.7 1.7 0 0 1-1.7-1.7V3.2a1.7 1.7 0 0 1 1.7-1.7Zm0 1.3a.4.4 0 0 0-.4.4v9.6c0 .2.2.4.4.4h6.4c.2 0 .4-.2.4-.4V3.2a.4.4 0 0 0-.4-.4H4.8Zm2 1.1h2.4a.4.4 0 0 1 0 .8H6.8a.4.4 0 0 1 0-.8Zm0 7.7h2.4a.4.4 0 0 1 0 .8H6.8a.4.4 0 0 1 0-.8Z"
    ]
  };

  function makeOsIcon(id) {
    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("class", "bs-os-icon");
    svg.setAttribute("viewBox", "0 0 16 16");
    svg.setAttribute("aria-hidden", "true");
    (OS_ICON_PATHS[id] || []).forEach(function (d) {
      var p = document.createElementNS(ns, "path");
      p.setAttribute("d", d);
      if (id === "linux") p.setAttribute("fill-rule", "evenodd");
      svg.appendChild(p);
    });
    return svg;
  }

  var state = {
    apps: [],
    incumbents: [],
    features: [],
    categories: [],
    orgs: [],
    stats: null,
    rankings: null,
    history: null,
    discovered: [],
    discoveredSnapshot: "",
    discoveredMinPct: null,
    snapshot: "",
    query: "",
    sort: "relevance",
    category: "",
    platform: "",
    need: [],
    officialOnly: false,
    guiOnly: false,
    includeUnknown: false,
    compare: [],
    activeChart: "categories",
    activeRank: "all_time",
    activeFx: "pure",
    initialApp: "",
    openAppId: "",
    radarTab: "all",
    radarQuery: "",
    radarSort: "stars",
    radarLimit: 12,
    simSelected: ["grep", "fd", "jq", "du"],
    inkStir: null
  };

  function el(tag, attrs, text) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (attrs[k] !== null && attrs[k] !== undefined) node.setAttribute(k, String(attrs[k]));
      });
    }
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function renderTokens(pre, lines) {
    pre.textContent = "";
    lines.forEach(function (segs, idx) {
      if (idx > 0) pre.appendChild(document.createTextNode("\n"));
      segs.forEach(function (seg) {
        if (seg[0]) pre.appendChild(el("span", { class: seg[0] }, seg[1]));
        else pre.appendChild(document.createTextNode(seg[1]));
      });
    });
  }

  function copyText(btn, text) {
    function flash() {
      var orig = btn.textContent;
      btn.setAttribute("data-copied", "true");
      btn.textContent = "copied";
      window.setTimeout(function () {
        btn.removeAttribute("data-copied");
        btn.textContent = orig;
      }, 1100);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(flash).catch(flash);
    } else {
      flash();
    }
  }

  /* Custom accessible dropdown replacing native OS select popups */
  function closeAllDropdowns(exceptWrap) {
    Object.keys(dropdownRegistry).forEach(function (id) {
      var api = dropdownRegistry[id];
      if (api.wrap !== exceptWrap) api.close();
    });
  }

  function syncDropdown(selectEl) {
    var api = dropdownRegistry[selectEl.id];
    if (!api) return;
    api.rebuild();
  }

  function enhanceSelect(selectEl) {
    if (!selectEl || dropdownRegistry[selectEl.id]) return;
    var wrap = el("div", { class: "bs-dd" });
    selectEl.parentNode.insertBefore(wrap, selectEl);
    wrap.appendChild(selectEl);

    var trigger = el("button", {
      type: "button",
      class: "bs-dd-trigger",
      "aria-haspopup": "listbox",
      "aria-expanded": "false",
      "aria-label": selectEl.getAttribute("aria-label") || "Select option"
    });
    var labelSpan = el("span", { class: "bs-dd-label" });
    trigger.appendChild(labelSpan);
    trigger.appendChild(el("span", { class: "bs-dd-caret", "aria-hidden": "true" }));

    var menu = el("ul", { class: "bs-dd-menu", role: "listbox", hidden: "hidden" });
    wrap.appendChild(trigger);
    wrap.appendChild(menu);

    function close() {
      wrap.classList.remove("is-open");
      trigger.setAttribute("aria-expanded", "false");
      menu.hidden = true;
    }

    function open() {
      closeAllDropdowns(wrap);
      wrap.classList.add("is-open");
      trigger.setAttribute("aria-expanded", "true");
      menu.hidden = false;
    }

    function rebuild() {
      menu.textContent = "";
      var opts = Array.prototype.slice.call(selectEl.options);
      var selected = opts.find(function (o) { return o.value === selectEl.value; }) || opts[0];
      labelSpan.textContent = selected ? selected.textContent : "";

      opts.forEach(function (opt) {
        var li = el("li", {
          class: "bs-dd-opt",
          role: "option",
          tabindex: "-1",
          "data-value": opt.value,
          "aria-selected": opt.value === selectEl.value ? "true" : "false"
        }, opt.textContent);
        li.addEventListener("click", function () {
          selectEl.value = opt.value;
          selectEl.dispatchEvent(new Event("change", { bubbles: true }));
          rebuild();
          close();
          trigger.focus();
        });
        menu.appendChild(li);
      });
    }

    trigger.addEventListener("click", function (ev) {
      ev.stopPropagation();
      if (wrap.classList.contains("is-open")) close();
      else open();
    });

    trigger.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowDown" || ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        open();
        var first = menu.querySelector('[aria-selected="true"]') || menu.querySelector(".bs-dd-opt");
        if (first) first.focus();
      } else if (ev.key === "Escape") {
        close();
      }
    });

    menu.addEventListener("keydown", function (ev) {
      var items = Array.prototype.slice.call(menu.querySelectorAll(".bs-dd-opt"));
      var idx = items.indexOf(document.activeElement);
      if (ev.key === "ArrowDown") {
        ev.preventDefault();
        items[(idx + 1) % items.length].focus();
      } else if (ev.key === "ArrowUp") {
        ev.preventDefault();
        items[(idx - 1 + items.length) % items.length].focus();
      } else if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        if (idx >= 0) items[idx].click();
      } else if (ev.key === "Escape") {
        ev.preventDefault();
        close();
        trigger.focus();
      }
    });

    dropdownRegistry[selectEl.id] = { wrap: wrap, close: close, rebuild: rebuild };
    rebuild();
  }

  function moveIndicator(groupEl) {
    var active = groupEl.querySelector('[aria-selected="true"]');
    var bar = groupEl.querySelector(".bs-tab-indicator");
    if (!active || !bar) return;
    bar.style.transform = "translateX(" + active.offsetLeft + "px) scaleX(" + (active.offsetWidth / 100) + ")";
  }

  function refreshAllIndicators() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-tab-group]"), moveIndicator);
  }

  function initInkCanvas() {
    var canvas = document.getElementById("ink-canvas");
    if (!canvas || REDUCED_MOTION || !canvas.getContext) return;
    var ctx = canvas.getContext("2d");
    var ripples = [];
    var raf = 0;
    var width = 0;
    var height = 0;

    function resize() {
      var rect = canvas.parentElement.getBoundingClientRect();
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = Math.max(1, rect.width);
      height = Math.max(1, rect.height);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function readColor(name) {
      return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || "rgba(220,31,58,0.24)";
    }

    function addRipple(x, y, strength) {
      if (ripples.length > 10) ripples.shift();
      ripples.push({ x: x, y: y, r: 10, max: 140 + strength * 110, alpha: 0.42 * strength });
      if (!raf) raf = requestAnimationFrame(step);
    }

    function step() {
      ctx.clearRect(0, 0, width, height);
      var ink = readColor("--bs-canvas-ink");
      var ring = readColor("--bs-canvas-ring");
      for (var i = ripples.length - 1; i >= 0; i--) {
        var p = ripples[i];
        p.r += 3.0;
        p.alpha *= 0.96;
        if (p.alpha < 0.015 || p.r > p.max) { ripples.splice(i, 1); continue; }
        ctx.save();
        ctx.globalAlpha = p.alpha;
        ctx.strokeStyle = i % 2 === 0 ? ink : ring;
        ctx.lineWidth = 1.3;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
      if (ripples.length > 0) raf = requestAnimationFrame(step);
      else raf = 0;
    }

    resize();
    window.addEventListener("resize", resize);
    var hero = canvas.parentElement;
    var lastMove = 0;
    hero.addEventListener("pointermove", function (ev) {
      var now = performance.now();
      if (now - lastMove < 110) return;
      lastMove = now;
      var rect = hero.getBoundingClientRect();
      addRipple(ev.clientX - rect.left, ev.clientY - rect.top, 0.65);
    });
    state.inkStir = function (strength) {
      addRipple(width * 0.5, height * 0.35, strength || 0.9);
    };
    state.inkStir(0.9);
  }

  function currentTheme() {
    return document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark";
  }

  function makeAppIcon(app, cls) {
    var official = APP_ICONS[app.id];
    if (official) {
      return el("img", { class: cls, src: official, alt: "", loading: "lazy" });
    }
    var src = window.BloodSheetFX ? window.BloodSheetFX.categoryIcon(app.category, currentTheme()) : "";
    return el("img", { class: cls, src: src, "data-cat-icon": app.category, alt: "" });
  }

  function refreshIconsForTheme(theme) {
    if (!window.BloodSheetFX) return;
    Array.prototype.forEach.call(document.querySelectorAll("img[data-cat-icon]"), function (img) {
      img.setAttribute("src", window.BloodSheetFX.categoryIcon(img.getAttribute("data-cat-icon"), theme));
    });
  }

  function applyTheme(name) {
    if (name !== "light" && name !== "dark") name = "dark";
    document.documentElement.setAttribute("data-theme", name);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", THEME_COLORS[name]);
    Array.prototype.forEach.call(document.querySelectorAll("[data-set-theme]"), function (btn) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-set-theme") === name ? "true" : "false");
    });
    try { localStorage.setItem(THEME_KEY, name); } catch (_) {}
    refreshIconsForTheme(name);
    if (themeRocker) themeRocker.setTheme(name);
    if (effectsStage) effectsStage.refreshTheme();
    if (transfuseRig) transfuseRig.refreshTheme();
    if (activeVial) activeVial.refreshTheme();
    if (state.inkStir) state.inkStir(0.9);
  }

  function initSfxToggle() {
    var btn = document.getElementById("sfx-toggle");
    if (!btn || !window.BloodSFX) return;
    function sync() {
      var on = window.BloodSFX.isEnabled();
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.textContent = on ? "sfx: on" : "sfx: off";
    }
    sync();
    btn.addEventListener("click", function () {
      var on = window.BloodSFX.toggle();
      sync();
      if (on) window.BloodSFX.snap();
    });
  }

  function initTheme() {
    var saved = "dark";
    try {
      var raw = localStorage.getItem(THEME_KEY);
      if (raw === "light" || raw === "dark") saved = raw;
    } catch (_) {}
    applyTheme(saved);
    if (window.BloodRocker) {
      themeRocker = window.BloodRocker.mount(document.getElementById("theme-rocker"), saved);
      var rockerEl = document.getElementById("theme-rocker");
      if (rockerEl) {
        rockerEl.addEventListener("click", function () {
          applyTheme(currentTheme() === "dark" ? "light" : "dark");
          if (window.BloodSFX) window.BloodSFX.snap();
        });
      }
    }
    Array.prototype.forEach.call(document.querySelectorAll("[data-set-theme]"), function (btn) {
      btn.addEventListener("click", function () {
        applyTheme(btn.getAttribute("data-set-theme"));
        if (window.BloodSFX) window.BloodSFX.snap();
      });
    });
  }

  function animateNumber(node, target) {
    if (REDUCED_MOTION || target === 0) { node.textContent = target.toLocaleString(); return; }
    var start = performance.now();
    function tick(now) {
      var t = Math.min(1, (now - start) / 480);
      node.textContent = Math.round(target * (1 - Math.pow(1 - t, 3))).toLocaleString();
      if (t < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  function isVerifiedOrg(app) {
    return Boolean(app && app.org && app.org.verified);
  }

  function isMonorepoSubpath(app) {
    return Boolean(app && (app.is_monorepo_subpath || app.subpath));
  }

  function makeBloodMeter(app) {
    var wrap = el("div", { class: "bs-blood-meter" });
    var pct = (typeof app.blood_pct === "number") ? Math.max(0, Math.min(100, app.blood_pct)) : null;
    if (pct === null) {
      wrap.appendChild(el("span", null, "Blood %: unknown"));
      return wrap;
    }
    var ns = "http://www.w3.org/2000/svg";
    var w = 68;
    var h = 7;
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("class", "bs-blood-svg");
    svg.setAttribute("width", String(w));
    svg.setAttribute("height", String(h));
    svg.setAttribute("viewBox", "0 0 " + w + " " + h);
    svg.setAttribute("aria-hidden", "true");
    var track = document.createElementNS(ns, "rect");
    track.setAttribute("class", "bs-blood-track");
    track.setAttribute("x", "0.5");
    track.setAttribute("y", "0.5");
    track.setAttribute("width", String(w - 1));
    track.setAttribute("height", String(h - 1));
    track.setAttribute("rx", "2");
    svg.appendChild(track);
    var fill = document.createElementNS(ns, "rect");
    fill.setAttribute("class", "bs-blood-fill");
    fill.setAttribute("x", "0");
    fill.setAttribute("y", "0");
    fill.setAttribute("width", String(Math.max(2, Math.round((pct / 100) * w))));
    fill.setAttribute("height", String(h));
    fill.setAttribute("rx", "2");
    svg.appendChild(fill);
    wrap.appendChild(svg);
    wrap.appendChild(el("span", null, "Blood " + pct.toFixed(1) + "%"));
    return wrap;
  }

  function makeStarHistorySvg(dates, values, compact) {
    var ns = "http://www.w3.org/2000/svg";
    var W = compact ? 420 : 580;
    var H = compact ? 112 : 196;
    var padL = 48;
    var padR = 20;
    var padT = 18;
    var padB = 26;
    var plotW = W - padL - padR;
    var plotH = H - padT - padB;
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("class", "bs-sh-svg");
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "GitHub star history");

    function sEl(tag, attrs, text) {
      var node = document.createElementNS(ns, tag);
      if (attrs) {
        Object.keys(attrs).forEach(function (k) { node.setAttribute(k, String(attrs[k])); });
      }
      if (text !== undefined) node.textContent = text;
      return node;
    }

    var pts = [];
    for (var i = 0; i < dates.length; i++) {
      if (typeof values[i] === "number") pts.push({ d: dates[i], v: values[i] });
    }
    if (!pts.length) {
      svg.appendChild(sEl("text", { x: W / 2, y: H / 2, "text-anchor": "middle", class: "bs-sh-label" }, "No star snapshots yet."));
      return svg;
    }

    for (var g = 0; g <= 2; g++) {
      var gy = padT + (plotH * g) / 2;
      svg.appendChild(sEl("line", { x1: padL, y1: gy, x2: W - padR, y2: gy, class: "bs-sh-grid" }));
    }

    if (pts.length === 1) {
      var cx = padL + plotW / 2;
      var cy = padT + plotH / 2;
      svg.appendChild(sEl("circle", { cx: cx, cy: cy, r: 5, class: "bs-sh-dot" }));
      svg.appendChild(sEl("text", { x: cx, y: cy - 12, "text-anchor": "middle", class: "bs-sh-val" }, pts[0].v.toLocaleString() + " ★"));
      svg.appendChild(sEl("text", { x: cx, y: H - 8, "text-anchor": "middle", class: "bs-sh-label" }, pts[0].d + " (1st snapshot)"));
      return svg;
    }

    var minV = pts[0].v;
    var maxV = pts[0].v;
    pts.forEach(function (p) { if (p.v < minV) minV = p.v; if (p.v > maxV) maxV = p.v; });
    var span = Math.max(1, maxV - minV);
    var coords = pts.map(function (p, idx) {
      var x = padL + (plotW * idx) / (pts.length - 1);
      var y = padT + plotH - ((p.v - minV) / span) * plotH;
      return [x, y, p];
    });
    var lineD = coords.map(function (c, idx) { return (idx === 0 ? "M" : "L") + c[0].toFixed(1) + " " + c[1].toFixed(1); }).join(" ");
    var areaD = lineD + " L" + coords[coords.length - 1][0].toFixed(1) + " " + (padT + plotH) + " L" + coords[0][0].toFixed(1) + " " + (padT + plotH) + " Z";
    svg.appendChild(sEl("path", { d: areaD, class: "bs-sh-area" }));
    svg.appendChild(sEl("path", { d: lineD, class: "bs-sh-line" }));
    var last = coords[coords.length - 1];
    svg.appendChild(sEl("circle", { cx: last[0].toFixed(1), cy: last[1].toFixed(1), r: 4.5, class: "bs-sh-dot" }));
    svg.appendChild(sEl("text", { x: padL - 6, y: padT + 4, "text-anchor": "end", class: "bs-sh-label" }, maxV.toLocaleString()));
    svg.appendChild(sEl("text", { x: padL - 6, y: padT + plotH + 3, "text-anchor": "end", class: "bs-sh-label" }, minV.toLocaleString()));
    svg.appendChild(sEl("text", { x: padL, y: H - 8, "text-anchor": "start", class: "bs-sh-label" }, pts[0].d));
    svg.appendChild(sEl("text", { x: W - padR, y: H - 8, "text-anchor": "end", class: "bs-sh-label" }, pts[pts.length - 1].d));
    return svg;
  }

  function siteOrigin() {
    return (window.location && window.location.origin && window.location.origin !== "null") ? window.location.origin : "https://bank.bloodpkgs.org";
  }

  function makeVerifiedBadge(org) {
    var wrap = el("span", { class: "bs-verified-badge", title: org.name + " (verified organization)" });
    wrap.appendChild(document.createTextNode(org.name));
    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("class", "bs-verified-icon");
    svg.setAttribute("viewBox", "0 0 16 16");
    svg.setAttribute("aria-hidden", "true");
    var circle = document.createElementNS(ns, "circle");
    circle.setAttribute("cx", "8");
    circle.setAttribute("cy", "8");
    circle.setAttribute("r", "7");
    circle.setAttribute("fill", "#DC1F3A");
    var path = document.createElementNS(ns, "path");
    path.setAttribute("d", "M4.8 8.2L7 10.4L11.4 5.9");
    path.setAttribute("fill", "none");
    path.setAttribute("stroke", "#F5F7FA");
    path.setAttribute("stroke-width", "1.8");
    path.setAttribute("stroke-linecap", "round");
    path.setAttribute("stroke-linejoin", "round");
    svg.appendChild(circle);
    svg.appendChild(path);
    wrap.appendChild(svg);
    return wrap;
  }

  function renderKpis() {
    var wrap = document.getElementById("kpi-grid");
    wrap.textContent = "";
    var verifiedCount = state.apps.filter(isVerifiedOrg).length;
    var activeInc = state.incumbents.filter(function (i) { return i.alternatives && i.alternatives.length > 0; }).length;
    var starsSum = state.apps.reduce(function (acc, a) { return acc + (isMonorepoSubpath(a) ? 0 : (a.stars || 0)); }, 0);
    [
      [state.apps.length, "apps"],
      [verifiedCount, "verified org"],
      [activeInc, "replaced tools"],
      [starsSum, "stars"]
    ].forEach(function (pair) {
      var card = el("div", { class: "bs-kpi" });
      var strong = el("strong", null, "0");
      card.appendChild(strong);
      card.appendChild(el("span", null, pair[1]));
      wrap.appendChild(card);
      animateNumber(strong, pair[0]);
    });
  }

  function renderRankings() {
    var list = document.getElementById("rankings-list");
    var cap = document.getElementById("rankings-caption");
    var note = document.getElementById("rankings-note");
    if (!list || !cap) return;
    list.textContent = "";
    var r = state.rankings;
    if (!r) {
      cap.textContent = "Rankings unavailable.";
      return;
    }
    if (note) {
      note.textContent = "Synced " + (r.metrics_snapshot || r.snapshot) + " · " + r.history_days + "d history. Monorepo sub-apps stay unranked.";
    }
    var yearTab = document.querySelector('[data-rank="year"]');
    if (yearTab && r.window_year) {
      yearTab.textContent = "top " + r.window_year;
    }
    var appMap = {};
    state.apps.forEach(function (a) { appMap[a.id] = a; });

    var rows = [];
    var mode = state.activeRank;
    if (mode === "all_time") {
      rows = (r.top_all_time || []).slice(0, 8);
      cap.textContent = "Top standalone repos by live GitHub stars";
    } else if (mode === "year") {
      rows = (r.top_year || []).slice(0, 8);
      cap.textContent = "Top standalone repos created in " + r.window_year;
    } else if (mode === "new_week") {
      rows = (r.new_this_week || []).slice(0, 8);
      cap.textContent = "Added to BloodBank in the last 7 days";
    } else if (mode === "new_month") {
      rows = (r.new_this_month || []).slice(0, 8);
      cap.textContent = "Added to BloodBank in the last 30 days";
    } else if (mode === "rising_week") {
      var rw = r.rising_week || { ready: false, collected_days: 0, required_days: 7, items: [] };
      if (!rw.ready) {
        list.appendChild(el("div", { class: "bs-rank-empty" },
          "Collecting daily GitHub snapshots (" + rw.collected_days + "/" + rw.required_days + " days). Verified 7-day star deltas appear automatically once a 7-day baseline exists."
        ));
        cap.textContent = "No synthetic trends";
        return;
      }
      rows = (rw.items || []).slice(0, 8);
      cap.textContent = "Fastest growing standalone repos over the last 7 days";
    } else if (mode === "verified") {
      rows = (r.verified_org_apps || []).slice(0, 10);
      cap.textContent = "Apps from manually verified organizations";
    }

    if (!rows.length) {
      list.appendChild(el("div", { class: "bs-rank-empty" }, "No entries in this window yet."));
      return;
    }

    var podiumCount = rows.length >= 3 ? 3 : 0;
    if (podiumCount > 0) {
      var podium = el("div", { class: "bs-podium" });
      rows.slice(0, podiumCount).forEach(function (entry, idx) {
        var app = appMap[entry.id];
        var card = el("button", { type: "button", class: idx === 0 ? "bs-podium-card is-first" : "bs-podium-card" });
        var head = el("div", { class: "bs-podium-head" });
        head.appendChild(makeAppIcon(app || entry, "bs-app-icon"));
        head.appendChild(el("span", { class: "bs-podium-num" }, "0" + (idx + 1)));
        card.appendChild(head);
        card.appendChild(el("div", { class: "bs-podium-name" }, entry.name));
        var badges = el("div", { class: "bs-badges" });
        if (entry.org && entry.org.verified) badges.appendChild(makeVerifiedBadge(entry.org));
        else badges.appendChild(el("span", { class: "bs-badge" }, entry.category));
        if (entry.category_rank && entry.category_rank <= 3 && entry.stars > 0 && !entry.is_monorepo_subpath) {
          badges.appendChild(el("span", { class: "bs-badge bs-badge-rank" }, "#" + entry.category_rank + " " + entry.category));
        }
        card.appendChild(badges);
        if (app && app.description) card.appendChild(el("div", { class: "bs-podium-desc" }, app.description));
        var foot = el("div", { class: "bs-podium-foot" });
        var metric = (mode === "rising_week" && typeof entry.delta === "number")
          ? ("+" + entry.delta.toLocaleString() + " ★")
          : (entry.is_monorepo_subpath ? "monorepo" : ((entry.stars || 0).toLocaleString() + " ★"));
        foot.appendChild(el("span", { class: "bs-rank-score" }, metric));
        if (app && typeof app.blood_pct === "number") {
          foot.appendChild(el("span", { class: "bs-rail-note" }, app.blood_pct.toFixed(0) + "% Blood"));
        } else {
          foot.appendChild(el("span", { class: "bs-rail-note" }, entry.category));
        }
        card.appendChild(foot);
        if (app) card.addEventListener("click", function () { openInspector(app); });
        podium.appendChild(card);
      });
      list.appendChild(podium);
    }

    rows.slice(podiumCount).forEach(function (entry, rIdx) {
      var idx = rIdx + podiumCount;
      var app = appMap[entry.id];
      var btn = el("button", { type: "button", class: "bs-rank-row" });
      btn.appendChild(el("span", { class: "bs-rank-pos" }, "#" + (idx + 1)));
      btn.appendChild(makeAppIcon(app || entry, "bs-app-icon"));
      var main = el("div", { class: "bs-rank-main" });
      var titleRow = el("div", { class: "bs-rank-title" });
      titleRow.appendChild(el("span", null, entry.name));
      if (entry.org && entry.org.verified) titleRow.appendChild(makeVerifiedBadge(entry.org));
      if (entry.category_rank && entry.category_rank <= 3 && entry.stars > 0 && !entry.is_monorepo_subpath) {
        titleRow.appendChild(el("span", { class: "bs-badge bs-badge-rank" }, "#" + entry.category_rank + " " + entry.category));
      }
      main.appendChild(titleRow);
      var metaParts = [entry.category];
      if (mode === "new_week" || mode === "new_month") {
        metaParts.push("added " + entry.added_at);
        if (entry.repo_created_at) metaParts.push("repo " + entry.repo_created_at);
      } else if (entry.is_monorepo_subpath) {
        metaParts.push("monorepo");
      } else if (entry.repo_created_at) {
        metaParts.push("created " + entry.repo_created_at);
      }
      main.appendChild(el("span", { class: "bs-rank-meta" }, metaParts.join(" · ")));
      btn.appendChild(main);

      var scoreText = "";
      if (mode === "rising_week" && typeof entry.delta === "number") {
        scoreText = "+" + entry.delta.toLocaleString() + " ★";
      } else if (entry.is_monorepo_subpath) {
        scoreText = "monorepo";
      } else {
        scoreText = (entry.stars || 0).toLocaleString() + " ★";
      }
      btn.appendChild(el("span", { class: "bs-rank-score" }, scoreText));
      if (app) btn.addEventListener("click", function () { openInspector(app); });
      list.appendChild(btn);
    });
  }

  function scoreApp(app, tokens, incumbentMap) {
    if (!tokens.length) return (isVerifiedOrg(app) ? 10 : 0) + (app.stars > 0 ? 5 : 0);
    var total = 0;
    for (var i = 0; i < tokens.length; i++) {
      var tok = tokens[i];
      var s = 0;
      var id = app.id.toLowerCase();
      var name = app.name.toLowerCase();
      if (id === tok || name === tok) s += 100;
      else if (id.indexOf(tok) !== -1 || name.indexOf(tok) !== -1) s += 45;
      for (var r = 0; r < app.replaces.length; r++) {
        var repId = app.replaces[r].id.toLowerCase();
        var inc = incumbentMap[repId];
        if (repId === tok) s += 80;
        else if (repId.indexOf(tok) !== -1) s += 30;
        else if (inc && inc.aliases.some(function (a) { return a.toLowerCase() === tok; })) s += 70;
      }
      if (app.category.toLowerCase() === tok) s += 20;
      if (app.description.toLowerCase().indexOf(tok) !== -1) s += 15;
      if (app.features.indexOf(tok) !== -1) s += 25;
      if (app.org && app.org.name.toLowerCase().indexOf(tok) !== -1) s += 20;
      if (s === 0) return -1;
      total += s;
    }
    if (isVerifiedOrg(app)) total += 10;
    if (app.stars > 0) total += 5;
    return total;
  }

  function renderChart() {
    var list = document.getElementById("chart-list");
    var cap = document.getElementById("chart-caption");
    var tot = document.getElementById("chart-total");
    list.textContent = "";
    if (state.activeChart === "history") {
      var box = el("div", { class: "bs-star-history" });
      if (state.history && state.history.dates && state.history.dates.length) {
        box.appendChild(makeStarHistorySvg(state.history.dates, state.history.total_standalone_stars || [], false));
        cap.textContent = state.history.days === 1
          ? "1 daily snapshot recorded (" + state.history.dates[0] + "). Curve grows every 12h."
          : "Combined stars across standalone repos (" + state.history.days + " days)";
        tot.textContent = "monorepo excluded";
      } else {
        box.appendChild(el("p", { class: "bs-rail-note" }, "History unavailable."));
        cap.textContent = "No snapshots";
        tot.textContent = "";
      }
      list.appendChild(box);
      return;
    }
    var rows = [];
    if (state.activeChart === "platforms") {
      var plats = (state.stats && state.stats.platforms) || [];
      if (!plats.length) {
        var pm = {};
        state.apps.forEach(function (a) {
          (a.platforms || []).forEach(function (p) { pm[p] = (pm[p] || 0) + 1; });
        });
        plats = Object.keys(pm).map(function (k) { return { id: k, apps: pm[k] }; })
          .sort(function (a, b) { return b.apps - a.apps || a.id.localeCompare(b.id); });
      }
      rows = plats.map(function (p) { return { label: p.id, val: p.apps, text: String(p.apps) }; });
      var bp = state.stats && state.stats.blood_purity;
      cap.textContent = (bp && typeof bp.median_pct === "number")
        ? "Declared platforms (median Blood purity " + bp.median_pct.toFixed(1) + "% across " + bp.measured_apps + " measured repos)"
        : "Declared platforms across curated apps";
      tot.textContent = state.snapshot;
    } else if (state.activeChart === "releases") {
      var rels = (state.stats && state.stats.recent_releases) || [];
      if (!rels.length) {
        list.appendChild(el("p", { class: "bs-rail-note" }, "No GitHub releases tracked yet."));
        cap.textContent = "Standalone GitHub releases";
        tot.textContent = "";
        return;
      }
      rels.slice(0, 10).forEach(function (rel) {
        var row = el("div", { class: "bs-row-between" });
        var left = el("div", { class: "bs-badges" });
        var link = el("a", { href: rel.url, target: "_blank", rel: "noopener noreferrer" }, rel.name);
        left.appendChild(link);
        left.appendChild(el("span", { class: "bs-badge" }, rel.tag));
        row.appendChild(left);
        row.appendChild(el("span", { class: "bs-rail-note" }, rel.released_at));
        list.appendChild(row);
      });
      var r14 = state.stats && state.stats.counts ? state.stats.counts.recent_releases_14d : 0;
      cap.textContent = r14 + " curated releases in the last 14 days";
      tot.textContent = "RSS ready";
      return;
    } else if (state.activeChart === "categories") {
      rows = state.categories.slice().sort(function (a, b) { return b.apps - a.apps; }).map(function (c) {
        return { label: c.id, val: c.apps, text: String(c.apps) };
      });
      cap.textContent = "Apps per category";
      tot.textContent = state.snapshot;
    } else if (state.activeChart === "features") {
      rows = state.features.slice().sort(function (a, b) { return b.apps - a.apps; }).slice(0, 8).map(function (f) {
        return { label: f.name, val: f.apps, text: String(f.apps) };
      });
      cap.textContent = "Verified claims only";
      tot.textContent = state.features.length + " features";
    } else if (state.activeChart === "stars") {
      rows = state.apps.filter(function (a) { return !isMonorepoSubpath(a) && a.stars > 0; })
        .sort(function (a, b) { return b.stars - a.stars; }).slice(0, 8)
        .map(function (a) { return { label: a.name, val: a.stars, text: a.stars.toLocaleString() }; });
      cap.textContent = "Standalone GitHub stars";
      tot.textContent = "monorepo excluded";
    } else {
      rows = state.incumbents.filter(function (i) { return i.alternatives && i.alternatives.length > 0; })
        .sort(function (a, b) { return b.alternatives.length - a.alternatives.length || a.id.localeCompare(b.id); })
        .slice(0, 8).map(function (i) { return { label: i.id, val: i.alternatives.length, text: String(i.alternatives.length) }; });
      cap.textContent = "Alternatives per tool";
      tot.textContent = "schema 1";
    }
    var max = rows.reduce(function (m, r) { return Math.max(m, r.val); }, 1);
    var fills = [];
    rows.forEach(function (r) {
      var row = el("div", { class: "bs-chart-row" });
      row.appendChild(el("span", { class: "bs-chart-label", title: r.label }, r.label));
      var track = el("div", { class: "bs-chart-track" });
      var fill = el("div", { class: "bs-chart-fill" });
      track.appendChild(fill);
      track.appendChild(el("div", { class: "bs-chart-void" }));
      row.appendChild(track);
      row.appendChild(el("span", { class: "bs-chart-val" }, r.text));
      list.appendChild(row);
      fills.push([fill, Math.max(5, Math.round((r.val / max) * 100))]);
    });
    requestAnimationFrame(function () {
      fills.forEach(function (pair) { pair[0].style.width = pair[1] + "%"; });
    });
  }

  function renderTransfuseSim() {
    var chips = document.getElementById("sim-chips");
    chips.textContent = "";
    var activeInc = state.incumbents.filter(function (i) { return i.alternatives && i.alternatives.length > 0; });
    activeInc.forEach(function (inc) {
      var on = state.simSelected.indexOf(inc.id) !== -1;
      var btn = el("button", { type: "button", class: "bs-chip", "aria-pressed": on ? "true" : "false" }, inc.id);
      btn.addEventListener("click", function () {
        var idx = state.simSelected.indexOf(inc.id);
        if (idx === -1) state.simSelected.push(inc.id);
        else state.simSelected.splice(idx, 1);
        if (window.BloodSFX) window.BloodSFX.pulse();
        renderTransfuseSim();
      });
      chips.appendChild(btn);
    });

    var direct = 0, partial = 0;
    var results = document.getElementById("sim-results");
    results.textContent = "";
    state.simSelected.forEach(function (incId) {
      var inc = activeInc.find(function (i) { return i.id === incId; });
      if (!inc) return;
      var best = inc.alternatives.slice().sort(function (a, b) {
        return (a.relation === "direct" ? 0 : 1) - (b.relation === "direct" ? 0 : 1);
      })[0];
      if (!best) return;
      if (best.relation === "direct") direct += 1;
      else partial += 1;
      results.appendChild(el("span", {
        class: best.relation === "direct" ? "bs-badge bs-badge-direct" : "bs-badge bs-badge-partial"
      }, inc.id + " -> " + best.id));
    });

    var total = direct + partial;
    document.getElementById("sim-summary").textContent = total ? direct + " direct · " + partial + " partial" : "Select tools above.";
    document.getElementById("sim-ratio-label").textContent = total ? Math.round((direct / total) * 100) + "% direct" : "";
    document.getElementById("sim-bar-direct").style.width = total ? (direct / total) * 100 + "%" : "0%";
    document.getElementById("sim-bar-partial").style.width = total ? (partial / total) * 100 + "%" : "0%";
    if (transfuseRig) transfuseRig.setRatio(direct, total);
  }

  function initTransfuseRig() {
    if (!window.BloodTransfuseRig) return;
    transfuseRig = window.BloodTransfuseRig.mount(
      document.getElementById("sim-dial-canvas"),
      document.getElementById("sim-gauge-canvas"),
      {
        onPreset: function (key) {
          if (Object.prototype.hasOwnProperty.call(SIM_PRESETS, key)) {
            state.simSelected = SIM_PRESETS[key].slice();
            renderTransfuseSim();
          }
        }
      }
    );
  }

  function bindKeyActivate(node, fn) {
    if (!node) return;
    node.addEventListener("click", fn);
    node.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); fn(); }
    });
  }

  function initEffectsStage() {
    if (!window.BloodSheetFX) return;
    var stage = document.getElementById("fx-stage");
    var wires = document.getElementById("fx-wires");
    if (!stage || !wires) return;
    var pureEl = document.getElementById("fx-pure-canvas");
    var envEl = document.getElementById("fx-env-canvas");
    var fsEl = document.getElementById("fx-fs-canvas");
    var stdioEl = document.getElementById("fx-stdio-canvas");
    effectsStage = window.BloodSheetFX.createEffectsStage(stage, wires, {
      fnChip: document.getElementById("fx-fn-canvas"),
      shield: pureEl,
      dial: envEl,
      drive: fsEl,
      scope: stdioEl
    });

    bindKeyActivate(pureEl, function () {
      if (effectsStage && effectsStage.rattlePure) effectsStage.rattlePure();
      if (window.BloodSFX) window.BloodSFX.lock();
      var cap = document.getElementById("wire-caption");
      if (cap) {
        cap.textContent = "Locked seal: caps: [] (zero host capabilities, refuses to open)";
        if (sealStatusTimer) window.clearTimeout(sealStatusTimer);
        sealStatusTimer = window.setTimeout(function () {
          sealStatusTimer = 0;
          if (EFFECTS_DECK[state.activeFx]) cap.textContent = EFFECTS_DECK[state.activeFx].caption;
        }, 1600);
      }
    });

    [["env", envEl], ["fs", fsEl], ["stdio", stdioEl]].forEach(function (pair) {
      bindKeyActivate(pair[1], function () {
        if (window.BloodSFX) window.BloodSFX.pulse();
        if (state.activeFx !== "cli" && state.activeFx !== "guard") {
          state.activeFx = "cli";
          var tabGroup = document.querySelector('[data-tab-group="effects"]');
          if (tabGroup) {
            Array.prototype.forEach.call(tabGroup.querySelectorAll("[data-fx]"), function (b) {
              b.setAttribute("aria-selected", b.getAttribute("data-fx") === "cli" ? "true" : "false");
            });
            moveIndicator(tabGroup);
          }
          renderEffectsDeck();
        }
        if (effectsStage && effectsStage.pulseCable) effectsStage.pulseCable(pair[0]);
      });
    });
  }

  function renderEffectsDeck() {
    var fx = EFFECTS_DECK[state.activeFx];
    document.getElementById("wire-fn-label").textContent = fx.fnLabel;
    document.getElementById("wire-caption").textContent = fx.caption;
    renderTokens(document.getElementById("fx-code"), fx.lines);
    if (effectsStage) effectsStage.setMode(fx.caps);
  }

  var drawerCloseTimer = 0;
  var compareCloseTimer = 0;

  function setScrollLock(locked) {
    document.documentElement.classList.toggle("is-locked", locked);
    document.body.classList.toggle("is-locked", locked);
  }

  function syncScrollLock() {
    var dOpen = !document.getElementById("drawer-backdrop").hidden;
    var cOpen = !document.getElementById("compare-backdrop").hidden;
    setScrollLock(dOpen || cOpen);
  }

  function openInspector(app) {
    if (drawerCloseTimer) { window.clearTimeout(drawerCloseTimer); drawerCloseTimer = 0; }
    disposeActiveVial();
    var back = document.getElementById("drawer-backdrop");
    var body = document.getElementById("drawer-body");
    var iconSlot = document.getElementById("drawer-icon");
    var vialCanvas = null;
    if (window.BloodVial) {
      var vialLabel = typeof app.blood_pct === "number"
        ? "Blood purity specimen vial: " + app.blood_pct.toFixed(1) + "%"
        : "Blood purity specimen vial: unmeasured";
      vialCanvas = el("canvas", { class: "bs-vial-canvas", role: "img", "aria-label": vialLabel });
    }
    if (iconSlot) {
      iconSlot.textContent = "";
      if (!APP_ICONS[app.id] && vialCanvas) {
        iconSlot.appendChild(vialCanvas);
      } else {
        iconSlot.appendChild(makeAppIcon(app, "bs-drawer-icon"));
      }
    }
    document.getElementById("drawer-title").textContent = app.name;
    var sub = document.getElementById("drawer-sub");
    sub.textContent = "";
    sub.appendChild(document.createTextNode(app.category + " · "));
    if (isVerifiedOrg(app)) {
      sub.appendChild(makeVerifiedBadge(app.org));
      if (isMonorepoSubpath(app)) sub.appendChild(document.createTextNode(" · monorepo"));
    } else {
      sub.appendChild(document.createTextNode((app.org && app.org.name ? app.org.name : "community") + (isMonorepoSubpath(app) ? " · monorepo" : "")));
    }
    body.textContent = "";
    if (APP_BANNERS[app.id]) {
      body.appendChild(el("img", { class: "bs-drawer-banner", src: APP_BANNERS[app.id], alt: app.name + " logo" }));
    }
    body.appendChild(el("p", { class: "bs-drawer-desc" }, app.description));

    var meta = el("div", { class: "bs-meta-grid" });
    var starsLabel = isMonorepoSubpath(app)
      ? ("Monorepo" + (app.monorepo_stars ? " (" + app.monorepo_stars.toLocaleString() + " repo)" : ""))
      : (app.stars.toLocaleString() + (typeof app.stars_delta_7d === "number" ? " (" + (app.stars_delta_7d >= 0 ? "+" : "") + app.stars_delta_7d + " 7d)" : ""));
    var rankLabel = (app.category_rank && !isMonorepoSubpath(app))
      ? ("#" + app.category_rank + " in " + app.category)
      : (isVerifiedOrg(app) ? app.org.name + " (verified)" : "Unranked");
    [
      ["License", app.license || "None declared"],
      ["Stars", starsLabel],
      ["Ranking", rankLabel],
      ["Blood %", typeof app.blood_pct === "number" ? (app.blood_pct.toFixed(1) + "% (" + app.blood_files + "/" + app.code_files + " files)") : "Unknown"],
      ["Platforms", app.platforms && app.platforms.length ? app.platforms.join(", ") : "Unknown"],
      ["Release", app.latest_release_tag || (app.checksum_verified ? "SHA-256 pinned" : "No release tag")],
      ["Added", app.added_at || app.verified_at || "—"],
      ["Category", app.category]
    ].forEach(function (pair) {
      var box = el("div", { class: "bs-meta-item" });
      box.appendChild(el("span", null, pair[0]));
      box.appendChild(el("strong", null, pair[1]));
      meta.appendChild(box);
    });
    body.appendChild(meta);
    if (typeof app.blood_pct === "number" || (APP_ICONS[app.id] && vialCanvas)) {
      var bRow = el("div", { class: "bs-row-between" });
      var bLeft = el("div", { class: "bs-badges" });
      if (APP_ICONS[app.id] && vialCanvas) {
        var vWrap = el("span", { class: "bs-vial-slot" });
        vWrap.appendChild(vialCanvas);
        bLeft.appendChild(vWrap);
      }
      bLeft.appendChild(makeBloodMeter(app));
      bRow.appendChild(bLeft);
      bRow.appendChild(el("span", { class: "bs-rail-note" }, typeof app.blood_pct === "number" ? "Measured by source bytes (GitHub tree)" : "Uncalibrated (no source byte measurement)"));
      body.appendChild(bRow);
    }
    if (vialCanvas && window.BloodVial) {
      activeVial = window.BloodVial.mount(vialCanvas, app.blood_pct);
    }

    var shSec = el("div");
    shSec.appendChild(el("h3", { class: "bs-drawer-section-title" }, "Star history"));
    var shBox = el("div", { class: "bs-star-history" });
    if (isMonorepoSubpath(app)) {
      shBox.appendChild(el("span", { class: "bs-rail-note" }, "Monorepo sub-app: individual stars are not tracked separately from " + app.repo_key + "."));
    } else if (state.history && state.history.dates && state.history.standalone_repos && state.history.standalone_repos[app.repo_key]) {
      shBox.appendChild(makeStarHistorySvg(state.history.dates, state.history.standalone_repos[app.repo_key], true));
      shBox.appendChild(el("span", { class: "bs-rail-note" }, state.history.days === 1 ? "First real snapshot saved; grows every 12h." : state.history.days + " daily snapshots."));
    } else {
      shBox.appendChild(el("span", { class: "bs-rail-note" }, "No star snapshots yet."));
    }
    shSec.appendChild(shBox);
    body.appendChild(shSec);

    var actionRow = el("div", { class: "bs-badges" });
    actionRow.appendChild(el("a", { class: "bs-btn bs-btn-primary", href: app.url, target: "_blank", rel: "noopener noreferrer" }, "Open repository"));
    var copyInfo = el("button", { type: "button", class: "bs-copy-btn" }, "Copy CLI cmd");
    copyInfo.addEventListener("click", function () { copyText(copyInfo, "bloodbank info " + app.id); });
    actionRow.appendChild(copyInfo);
    body.appendChild(actionRow);

    var showcaseUrl = siteOrigin() + "/?app=" + encodeURIComponent(app.id);
    var shareBar = el("div", { class: "bs-drawer-share" });
    shareBar.appendChild(el("span", { class: "bs-rail-label" }, "share"));
    var copyLink = el("button", { type: "button", class: "bs-copy-btn" }, "Copy showcase link");
    copyLink.addEventListener("click", function () { copyText(copyLink, showcaseUrl); });
    var copyPost = el("button", { type: "button", class: "bs-copy-btn" }, "Copy launch post");
    copyPost.addEventListener("click", function () {
      var rankBit = (!isMonorepoSubpath(app) && app.category_rank && app.category_rank <= 3)
        ? (" (#" + app.category_rank + " in " + app.category + ")")
        : "";
      var statsBits = [];
      if (!isMonorepoSubpath(app) && app.stars > 0) statsBits.push(app.stars.toLocaleString() + " GitHub stars");
      if (typeof app.blood_pct === "number") statsBits.push(app.blood_pct.toFixed(1) + "% Blood");
      var statsTxt = statsBits.length ? (" (" + statsBits.join(", ") + ")") : "";
      copyText(copyPost, app.name + " is on BloodBank" + rankBit + statsTxt + ". " + showcaseUrl);
    });
    shareBar.appendChild(copyLink);
    shareBar.appendChild(copyPost);
    body.appendChild(shareBar);

    var badgeSec = el("div", { class: "bs-embed-sec" });
    badgeSec.appendChild(el("h3", { class: "bs-drawer-section-title" }, "Embeds (README, auto-updated every 12h)"));
    var badgeTheme = document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark";
    var embedKinds = [
      { id: "card", label: "Featured card", dir: "apps", w: 328, h: 56 },
      { id: "specimen", label: "Specimen", dir: "specimen", w: 520, h: 168 },
      { id: "ticket", label: "Label ticket", dir: "ticket", w: 360, h: 108 }
    ];
    if (!isMonorepoSubpath(app) && state.history && state.history.standalone_repos && state.history.standalone_repos[app.repo_key]) {
      embedKinds.push({ id: "pulse", label: "CRT pulse", dir: "pulse", w: 560, h: 212 });
      embedKinds.push({ id: "stars", label: "Star history", dir: "stars", w: 560, h: 200 });
    }
    if (typeof app.blood_pct === "number") {
      embedKinds.push({ id: "vial", label: "Blood vial", dir: "vial", w: 292, h: 86 });
    }
    embedKinds.push({ id: "pill", label: "Compact pill", dir: "pill", w: 180, h: 20 });
    if (typeof app.blood_pct === "number") {
      embedKinds.push({ id: "purity", label: "Blood %", dir: "purity", w: 120, h: 20 });
    }
    var activeEmbed = embedKinds[0];

    var kindRow = el("div", { class: "bs-chip-group" });
    var kindBtns = [];
    var badgeBox = el("div", { class: "bs-badge-preview" });
    var badgeImg = el("img", {
      class: "bs-badge-img",
      src: "./badge/apps/" + app.id + (badgeTheme === "light" ? "-light" : "") + ".svg",
      alt: app.name + " on BloodBank"
    });
    var sw = el("div", { class: "bs-badge-switch" });
    var swDark = el("button", { type: "button", class: "bs-chip", "aria-pressed": badgeTheme === "dark" ? "true" : "false" }, "dark");
    var swLight = el("button", { type: "button", class: "bs-chip", "aria-pressed": badgeTheme === "light" ? "true" : "false" }, "light");
    var badgePre = el("pre", { class: "bs-source" });

    function updateAppBadge(t, kindObj) {
      badgeTheme = t;
      if (kindObj) activeEmbed = kindObj;
      var suffix = t === "light" ? "-light" : "";
      var rel = "./badge/" + activeEmbed.dir + "/" + app.id + suffix + ".svg";
      badgeImg.setAttribute("src", rel);
      badgeImg.setAttribute("alt", app.name + " " + activeEmbed.label + " on BloodBank");
      if (activeEmbed.id === "stars" || activeEmbed.id === "pulse" || activeEmbed.id === "specimen" || activeEmbed.id === "ticket" || activeEmbed.id === "vial") {
        badgeImg.setAttribute("width", String(activeEmbed.w));
        badgeImg.removeAttribute("height");
      } else {
        badgeImg.removeAttribute("width");
        badgeImg.setAttribute("height", String(activeEmbed.h));
      }
      swDark.setAttribute("aria-pressed", t === "dark" ? "true" : "false");
      swLight.setAttribute("aria-pressed", t === "light" ? "true" : "false");
      kindBtns.forEach(function (pair) {
        pair[0].setAttribute("aria-pressed", pair[1].id === activeEmbed.id ? "true" : "false");
      });
      var origin = siteOrigin();
      var imgUrl = origin + "/badge/" + activeEmbed.dir + "/" + app.id + suffix + ".svg";
      var linkUrl = origin + "/?app=" + encodeURIComponent(app.id);
      badgePre.textContent = "[![" + app.name + " on BloodBank](" + imgUrl + ")](" + linkUrl + ")";
    }

    embedKinds.forEach(function (k) {
      var kb = el("button", { type: "button", class: "bs-chip", "aria-pressed": k.id === activeEmbed.id ? "true" : "false" }, k.label);
      kb.addEventListener("click", function () { updateAppBadge(badgeTheme, k); });
      kindBtns.push([kb, k]);
      kindRow.appendChild(kb);
    });
    swDark.addEventListener("click", function () { updateAppBadge("dark"); });
    swLight.addEventListener("click", function () { updateAppBadge("light"); });
    sw.appendChild(swDark);
    sw.appendChild(swLight);
    badgeBox.appendChild(badgeImg);
    badgeBox.appendChild(sw);
    badgeSec.appendChild(kindRow);
    badgeSec.appendChild(badgeBox);
    badgeSec.appendChild(badgePre);
    var badgeActions = el("div", { class: "bs-badges" });
    var copyMd = el("button", { type: "button", class: "bs-copy-btn" }, "Copy Markdown");
    copyMd.addEventListener("click", function () { copyText(copyMd, badgePre.textContent.trim()); });
    var copyHtml = el("button", { type: "button", class: "bs-copy-btn" }, "Copy HTML");
    copyHtml.addEventListener("click", function () {
      var suffix = badgeTheme === "light" ? "-light" : "";
      var origin = siteOrigin();
      var linkUrl = origin + "/?app=" + encodeURIComponent(app.id);
      var imgUrl = origin + "/badge/" + activeEmbed.dir + "/" + app.id + suffix + ".svg";
      var html = '<a href="' + linkUrl + '"><img src="' + imgUrl + '" alt="' + app.name + ' on BloodBank"></a>';
      copyText(copyHtml, html);
    });
    badgeActions.appendChild(copyMd);
    badgeActions.appendChild(copyHtml);
    badgeSec.appendChild(badgeActions);
    updateAppBadge(badgeTheme, activeEmbed);
    body.appendChild(badgeSec);

    if (app.replaces.length) {
      var repSec = el("div");
      repSec.appendChild(el("h3", { class: "bs-drawer-section-title" }, "Replaces"));
      var repList = el("div", { class: "bs-rep-list" });
      app.replaces.forEach(function (r) {
        var rc = el("div", { class: "bs-rep-card" });
        var rh = el("div", { class: "bs-row-between" });
        rh.appendChild(el("strong", null, r.id));
        rh.appendChild(el("span", { class: r.relation === "direct" ? "bs-badge bs-badge-direct" : "bs-badge bs-badge-partial" }, r.relation));
        rc.appendChild(rh);
        if (r.note) rc.appendChild(el("p", null, r.note));
        repList.appendChild(rc);
      });
      repSec.appendChild(repList);
      body.appendChild(repSec);
    }

    var pre = el("pre", { class: "bs-source" });
    var orgNote = isVerifiedOrg(app)
      ? "  # verified org: " + app.org.name
      : (app.org && app.org.name ? "  # org: " + app.org.name : "  # community");
    renderTokens(pre, [
      [["tk-k", "id"], ["tk-p", " = "], ["tk-s", JSON.stringify(app.id)]],
      [["tk-k", "name"], ["tk-p", " = "], ["tk-s", JSON.stringify(app.name)]],
      [["tk-k", "repository"], ["tk-p", " = "], ["tk-s", JSON.stringify(app.repository)]],
      [["tk-k", "category"], ["tk-p", " = "], ["tk-s", JSON.stringify(app.category)]],
      [["tk-k", "license"], ["tk-p", " = "], ["tk-s", JSON.stringify(app.license || "")]],
      [["tk-k", "official"], ["tk-p", " = "], ["tk-n", String(app.official)], ["tk-c", orgNote]]
    ]);
    var det = el("details", { class: "bs-details", open: "open" });
    det.appendChild(el("summary", null, "Manifest (TOML)"));
    var db = el("div", { class: "bs-details-body" });
    db.appendChild(pre);
    det.appendChild(db);
    body.appendChild(det);

    var featDet = el("details", { class: "bs-details" });
    featDet.appendChild(el("summary", null, "Features (" + app.features.length + " known)"));
    var fdb = el("div", { class: "bs-details-body" });
    var tw = el("div", { class: "bs-table-wrap" });
    var tbl = el("table", { class: "bs-table" });
    var tb = el("tbody");
    state.features.forEach(function (f) {
      var has = app.features.indexOf(f.id) !== -1;
      var tr = el("tr");
      tr.appendChild(el("th", null, f.name));
      tr.appendChild(el("td", { class: has ? "bs-cell-yes" : "bs-cell-unk" }, has ? "yes" : "unknown"));
      tb.appendChild(tr);
    });
    tbl.appendChild(tb);
    tw.appendChild(tbl);
    fdb.appendChild(tw);
    featDet.appendChild(fdb);
    body.appendChild(featDet);

    state.openAppId = app.id;
    syncUrl();
    back.hidden = false;
    setScrollLock(true);
    requestAnimationFrame(function () { back.classList.add("is-open"); });
  }

  function closeInspector() {
    var back = document.getElementById("drawer-backdrop");
    if (back.hidden) return;
    disposeActiveVial();
    state.openAppId = "";
    syncUrl();
    back.classList.remove("is-open");
    if (drawerCloseTimer) window.clearTimeout(drawerCloseTimer);
    drawerCloseTimer = window.setTimeout(function () {
      drawerCloseTimer = 0;
      back.hidden = true;
      syncScrollLock();
    }, 180);
  }

  function closeCompareModal() {
    var back = document.getElementById("compare-backdrop");
    if (back.hidden) return;
    back.classList.remove("is-open");
    if (compareCloseTimer) window.clearTimeout(compareCloseTimer);
    compareCloseTimer = window.setTimeout(function () {
      compareCloseTimer = 0;
      back.hidden = true;
      syncScrollLock();
    }, 180);
  }

  function syncUrl() {
    var p = new URLSearchParams();
    if (state.query) p.set("q", state.query);
    if (state.category) p.set("cat", state.category);
    if (state.platform) p.set("platform", state.platform);
    if (state.need.length) p.set("need", state.need.join(","));
    if (state.officialOnly) p.set("official", "1");
    if (state.guiOnly) p.set("gui", "1");
    if (state.openAppId) p.set("app", state.openAppId);
    var qs = p.toString();
    try { window.history.replaceState(null, "", qs ? ("?" + qs) : window.location.pathname); } catch (_) {}
  }

  function restoreUrl() {
    try {
      var p = new URLSearchParams(window.location.search);
      state.query = p.get("q") || "";
      state.category = p.get("cat") || "";
      state.platform = p.get("platform") || "";
      state.need = p.get("need") ? p.get("need").split(",").filter(Boolean) : [];
      state.officialOnly = p.get("official") === "1";
      state.guiOnly = p.get("gui") === "1";
      state.initialApp = p.get("app") || "";
      document.getElementById("search-input").value = state.query;
      document.getElementById("official-only").checked = state.officialOnly;
      document.getElementById("gui-only").checked = state.guiOnly;
    } catch (_) {}
  }

  function renderCatalog() {
    var incMap = {};
    state.incumbents.forEach(function (i) { incMap[i.id.toLowerCase()] = i; });
    var tokens = state.query.trim().toLowerCase() ? state.query.trim().toLowerCase().split(/\s+/) : [];
    var unknownLeftOut = 0;
    var rows = [];

    state.apps.forEach(function (app) {
      if (state.category && app.category !== state.category) return;
      if (state.officialOnly && !isVerifiedOrg(app)) return;
      if (state.guiOnly && !app.gui) return;
      if (state.platform) {
        var plats = app.platforms || [];
        if (!plats.length) {
          if (!state.includeUnknown) { unknownLeftOut += 1; return; }
        } else if (plats.indexOf(state.platform) === -1) {
          return;
        }
      }
      var sc = scoreApp(app, tokens, incMap);
      if (sc < 0) return;
      var hasAll = state.need.every(function (fid) { return app.features.indexOf(fid) !== -1; });
      if (!hasAll && !state.includeUnknown) { unknownLeftOut += 1; return; }
      rows.push({ app: app, score: sc, missingClaim: !hasAll });
    });

    rows.sort(function (a, b) {
      if (state.sort === "name") return a.app.name.localeCompare(b.app.name);
      if (state.sort === "stars") return (b.app.stars - a.app.stars) || a.app.id.localeCompare(b.app.id);
      if (a.missingClaim !== b.missingClaim) return a.missingClaim ? 1 : -1;
      return (b.score - a.score) || (b.app.stars - a.app.stars) || a.app.id.localeCompare(b.app.id);
    });

    document.getElementById("result-count").textContent = rows.length + " apps";
    document.getElementById("unknown-note").textContent = unknownLeftOut > 0 ? unknownLeftOut + " unknown hidden" : "";

    var grid = document.getElementById("apps-grid");
    grid.textContent = "";
    if (!rows.length) { grid.appendChild(el("p", { class: "bs-rail-note" }, "No matching apps.")); return; }

    rows.forEach(function (row) {
      var app = row.app;
      var cardCls = "bs-card";
      if (!isMonorepoSubpath(app) && app.category_rank && app.stars > 0) {
        if (app.category_rank === 1) cardCls += " is-first-rank";
        else if (app.category_rank <= 3) cardCls += " is-top-rank";
      }
      var card = el("article", { class: cardCls });
      var head = el("div", { class: "bs-card-head" });
      var left = el("div", { class: "bs-app-head-left" });
      left.appendChild(makeAppIcon(app, "bs-app-icon"));
      var title = el("h3", { class: "bs-card-title" });
      title.appendChild(el("a", { href: app.url, target: "_blank", rel: "noopener noreferrer" }, app.name));
      left.appendChild(title);
      head.appendChild(left);
      head.appendChild(el("span", { class: "bs-badge" }, app.category));
      card.appendChild(head);
      card.appendChild(el("p", { class: "bs-card-desc" }, app.description));

      var badges = el("div", { class: "bs-badges" });
      if (isVerifiedOrg(app)) badges.appendChild(makeVerifiedBadge(app.org));
      if (!isMonorepoSubpath(app) && app.category_rank && app.category_rank <= 3 && app.stars > 0) {
        badges.appendChild(el("span", { class: "bs-badge bs-badge-rank" }, "#" + app.category_rank + " " + app.category));
      }
      app.replaces.slice(0, 2).forEach(function (r) {
        badges.appendChild(el("span", { class: r.relation === "direct" ? "bs-badge bs-badge-direct" : "bs-badge bs-badge-partial" }, r.id));
      });
      app.features.slice(0, 2).forEach(function (f) { badges.appendChild(el("span", { class: "bs-badge bs-badge-info" }, f)); });
      if (app.latest_release_tag) badges.appendChild(el("span", { class: "bs-badge bs-badge-info" }, app.latest_release_tag));
      var extra = Math.max(0, app.features.length - 2) + Math.max(0, app.replaces.length - 2);
      if (extra > 0) badges.appendChild(el("span", { class: "bs-badge" }, "+" + extra));
      if (row.missingClaim) badges.appendChild(el("span", { class: "bs-badge" }, "unknown"));
      card.appendChild(badges);
      var meterRow = el("div", { class: "bs-row-between" });
      meterRow.appendChild(makeBloodMeter(app));
      if (app.platforms && app.platforms.length) {
        var osRow = el("span", { class: "bs-os-row", title: "Platforms: " + app.platforms.join(", ") });
        app.platforms.forEach(function (pid) {
          if (OS_ICON_PATHS[pid]) osRow.appendChild(makeOsIcon(pid));
        });
        meterRow.appendChild(osRow);
      }
      card.appendChild(meterRow);

      var foot = el("div", { class: "bs-card-foot" });
      var footText = isMonorepoSubpath(app)
        ? ((app.license || "MIT") + " · monorepo")
        : ((app.license || "—") + " · " + app.stars.toLocaleString() + " ★" + (typeof app.stars_delta_7d === "number" && app.stars_delta_7d > 0 ? " (+" + app.stars_delta_7d + ")" : ""));
      foot.appendChild(el("span", { class: "bs-card-meta-num" }, footText));
      var actions = el("div", { class: "bs-card-actions" });
      var insBtn = el("button", { type: "button", class: "bs-btn" }, "Inspect");
      insBtn.addEventListener("click", function () { openInspector(app); });
      actions.appendChild(insBtn);

      var cmpActive = state.compare.indexOf(app.id) !== -1;
      var cmpBtn = el("button", { type: "button", class: "bs-btn", "aria-pressed": cmpActive ? "true" : "false" }, cmpActive ? "Added" : "Compare");
      cmpBtn.setAttribute("aria-label", "Compare " + app.name);
      cmpBtn.addEventListener("click", function () {
        var idx = state.compare.indexOf(app.id);
        if (idx !== -1) state.compare.splice(idx, 1);
        else if (state.compare.length < 4) state.compare.push(app.id);
        renderCompare();
        renderCatalog();
      });
      actions.appendChild(cmpBtn);
      foot.appendChild(actions);
      card.appendChild(foot);
      grid.appendChild(card);
    });
  }

  function renderFilterControls() {
    var sel = document.getElementById("category-select");
    sel.textContent = "";
    sel.appendChild(el("option", { value: "" }, "All categories (" + state.apps.length + ")"));
    state.categories.forEach(function (c) { sel.appendChild(el("option", { value: c.id }, c.id + " (" + c.apps + ")")); });
    sel.value = state.category;
    syncDropdown(sel);

    var platWrap = document.getElementById("platform-chips");
    if (platWrap) {
      platWrap.textContent = "";
      platWrap.className = "bs-platform-switch";
      var labelNode = platWrap.parentElement ? platWrap.parentElement.querySelector(".bs-rail-label") : null;
      if (labelNode) {
        var activePair = PLATFORM_LIST.find(function (pair) { return pair[0] === state.platform; });
        labelNode.textContent = activePair ? ("platform · " + activePair[1]) : "platform · all";
      }
      PLATFORM_LIST.forEach(function (pair) {
        var pid = pair[0];
        var label = pair[1];
        var cnt = state.apps.filter(function (a) { return (a.platforms || []).indexOf(pid) !== -1; }).length;
        var pbtn = el("button", {
          type: "button",
          "aria-pressed": state.platform === pid ? "true" : "false",
          "aria-label": label + " (" + cnt + " apps)",
          title: label + " (" + cnt + ")"
        });
        pbtn.appendChild(makeOsIcon(pid));
        pbtn.appendChild(el("span", null, String(cnt)));
        pbtn.addEventListener("click", function () {
          state.platform = state.platform === pid ? "" : pid;
          if (window.BloodSFX) window.BloodSFX.snap();
          syncUrl(); renderFilterControls(); renderCatalog();
        });
        platWrap.appendChild(pbtn);
      });
    }

    var featWrap = document.getElementById("feature-chips");
    featWrap.textContent = "";
    state.features.forEach(function (f) {
      if (!f.apps) return;
      var btn = el("button", { type: "button", class: "bs-chip", "aria-pressed": state.need.indexOf(f.id) !== -1 ? "true" : "false" }, f.name);
      btn.addEventListener("click", function () {
        var idx = state.need.indexOf(f.id);
        if (idx === -1) state.need.push(f.id);
        else state.need.splice(idx, 1);
        if (window.BloodSFX) window.BloodSFX.pulse();
        syncUrl(); renderFilterControls(); renderCatalog();
      });
      featWrap.appendChild(btn);
    });
  }

  function renderCompare() {
    var bar = document.getElementById("compare-bar");
    if (!state.compare.length) {
      bar.hidden = true;
      closeCompareModal();
      return;
    }
    bar.hidden = false;
    document.getElementById("compare-summary").textContent = "Compare (" + state.compare.length + "/4): " + state.compare.join(", ");
    var openBtn = document.getElementById("compare-open");
    openBtn.disabled = state.compare.length < 2;
    openBtn.textContent = state.compare.length < 2 ? "Pick 1 more" : "Compare (" + state.compare.length + ")";
  }

  function showCompareTable() {
    if (compareCloseTimer) { window.clearTimeout(compareCloseTimer); compareCloseTimer = 0; }
    var back = document.getElementById("compare-backdrop");
    var panel = document.getElementById("compare-panel");
    panel.textContent = "";
    if (state.compare.length < 2) return;
    var selected = state.compare.map(function (id) { return state.apps.find(function (a) { return a.id === id; }); }).filter(Boolean);
    var featIds = [];
    selected.forEach(function (a) { a.features.forEach(function (f) { if (featIds.indexOf(f) === -1) featIds.push(f); }); });
    featIds.sort();
    var table = el("table", { class: "bs-table" });
    var thead = el("thead");
    var hr = el("tr");
    hr.appendChild(el("th", null, "Field"));
    selected.forEach(function (a) { hr.appendChild(el("th", null, a.name)); });
    thead.appendChild(hr);
    table.appendChild(thead);
    var tbody = el("tbody");
    [
      ["Category", function (a) { return a.category; }],
      ["Organization", function (a) { return a.org ? (a.org.name + (a.org.verified ? " (verified)" : "")) : "—"; }],
      ["License", function (a) { return a.license || "—"; }],
      ["Stars", function (a) { return isMonorepoSubpath(a) ? "Monorepo" : a.stars.toLocaleString(); }],
      ["Category rank", function (a) { return (!isMonorepoSubpath(a) && a.category_rank) ? ("#" + a.category_rank + " " + a.category) : "—"; }],
      ["Blood %", function (a) { return typeof a.blood_pct === "number" ? a.blood_pct.toFixed(1) + "%" : "unknown"; }],
      ["Platforms", function (a) { return a.platforms && a.platforms.length ? a.platforms.join(", ") : "unknown"; }],
      ["Checksum", function (a) { return a.checksum_verified ? "SHA-256 pinned" : "Unverified"; }],
      ["Replaces", function (a) { return a.replaces.map(function (r) { return r.id + " (" + r.relation + ")"; }).join(", ") || "—"; }]
    ].forEach(function (pair) {
      var tr = el("tr");
      tr.appendChild(el("th", null, pair[0]));
      selected.forEach(function (a) { tr.appendChild(el("td", null, pair[1](a))); });
      tbody.appendChild(tr);
    });
    featIds.forEach(function (fid) {
      var tr = el("tr");
      tr.appendChild(el("th", null, fid));
      selected.forEach(function (a) {
        var has = a.features.indexOf(fid) !== -1;
        tr.appendChild(el("td", { class: has ? "bs-cell-yes" : "bs-cell-unk" }, has ? "yes" : "unknown"));
      });
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    panel.appendChild(table);
    back.hidden = false;
    setScrollLock(true);
    requestAnimationFrame(function () { back.classList.add("is-open"); });
  }

  function loadDataPreview(url) {
    document.getElementById("data-raw-link").setAttribute("href", url);
    var pre = document.getElementById("data-preview");
    pre.textContent = "Loading...";
    fetch(url).then(function (r) { return r.text(); }).then(function (txt) {
      pre.textContent = txt.length > 2200 ? txt.slice(0, 2200) + "\n... (truncated)" : txt;
      pre.dataset.raw = txt;
    }).catch(function () { pre.textContent = "Failed to load."; });
  }

  function renderRadar() {
    var list = document.getElementById("radar-list");
    var cap = document.getElementById("radar-caption");
    var note = document.getElementById("radar-note");
    var moreBtn = document.getElementById("radar-more");
    if (!list || !cap) return;
    list.textContent = "";
    var all = state.discovered || [];
    if (note && state.discoveredSnapshot) {
      var pctNote = typeof state.discoveredMinPct === "number" ? " (>= " + state.discoveredMinPct + "% Blood)" : "";
      note.textContent = "Snapshot " + state.discoveredSnapshot + " · " + all.length + " unlisted repos" + pctNote + ". Unreviewed until promoted.";
    }
    var q = state.radarQuery.trim().toLowerCase();
    var rows = all.filter(function (item) {
      if (state.radarTab === "package" && !item.has_package_blood) return false;
      if (state.radarTab === "corroborated" && (!item.sources || item.sources.length < 2)) return false;
      if (state.radarTab === "official" && !item.official) return false;
      if (!q) return true;
      var hay = [
        item.repo || "",
        item.subpath || "",
        item.description || "",
        (item.topics || []).join(" ")
      ].join(" ").toLowerCase();
      return hay.indexOf(q) !== -1;
    });
    rows.sort(function (a, b) {
      if (state.radarSort === "blood_pct") {
        var pa = (a.blood_stats && typeof a.blood_stats.blood_pct === "number") ? a.blood_stats.blood_pct : -1;
        var pb = (b.blood_stats && typeof b.blood_stats.blood_pct === "number") ? b.blood_stats.blood_pct : -1;
        if (pb !== pa) return pb - pa;
      } else if (state.radarSort === "pushed_at") {
        var da = a.pushed_at || "";
        var db = b.pushed_at || "";
        if (db !== da) return db < da ? -1 : 1;
      }
      return (b.stars || 0) - (a.stars || 0);
    });
    var total = rows.length;
    var shown = rows.slice(0, state.radarLimit);
    if (!shown.length) {
      list.appendChild(el("div", { class: "bs-rank-empty" }, "No unreviewed repositories match this filter."));
      cap.textContent = "0 of " + all.length + " discovered";
      if (moreBtn) moreBtn.hidden = true;
      return;
    }
    shown.forEach(function (item) {
      var rawUrl = item.repository || "";
      var safeUrl = rawUrl.indexOf("https://github.com/") === 0
        ? (item.subpath ? rawUrl + "/tree/HEAD/" + item.subpath : rawUrl)
        : "#radar";
      var row = el("a", {
        class: "bs-radar-row",
        href: safeUrl,
        target: "_blank",
        rel: "noopener noreferrer"
      });
      var main = el("div", { class: "bs-rank-main" });
      var title = el("div", { class: "bs-rank-title" });
      title.appendChild(el("span", null, item.subpath ? (item.repo + "#" + item.subpath) : item.repo));
      title.appendChild(el("span", { class: "bs-badge bs-badge-unreviewed" }, "unreviewed"));
      if (item.has_package_blood) title.appendChild(el("span", { class: "bs-badge bs-badge-info" }, "package.blood"));
      if (item.license) title.appendChild(el("span", { class: "bs-badge bs-badge-info" }, item.license));
      if (item.sources && item.sources.length >= 2) {
        title.appendChild(el("span", { class: "bs-badge bs-badge-partial" }, item.sources.length + " sources"));
      }
      main.appendChild(title);
      if (item.description) main.appendChild(el("span", { class: "bs-radar-desc" }, item.description));
      var meta = [];
      if (item.pushed_at) meta.push("pushed " + item.pushed_at);
      if (item.sources && item.sources.length) meta.push(item.sources.slice(0, 2).join(", "));
      main.appendChild(el("span", { class: "bs-rank-meta" }, meta.join(" · ")));
      row.appendChild(main);

      var side = el("div", { class: "bs-radar-side" });
      side.appendChild(el("span", { class: "bs-rank-score" }, (item.stars || 0).toLocaleString() + " ★"));
      if (item.blood_stats && typeof item.blood_stats.blood_pct === "number") {
        side.appendChild(el("span", { class: "bs-rank-meta" }, item.blood_stats.blood_pct.toFixed(1) + "% Blood"));
      }
      row.appendChild(side);
      list.appendChild(row);
    });
    cap.textContent = "Showing " + shown.length + " of " + total + " unreviewed · no install authority";
    if (moreBtn) {
      if (total > shown.length) {
        var rem = Math.min(24, total - shown.length);
        moreBtn.textContent = "Show more (+" + rem + ")";
        moreBtn.hidden = false;
      } else {
        moreBtn.hidden = true;
      }
    }
  }

  function bindTabs() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-rank]"), function (btn) {
      btn.addEventListener("click", function () {
        state.activeRank = btn.getAttribute("data-rank");
        Array.prototype.forEach.call(btn.parentElement.querySelectorAll("[data-rank]"), function (b) { b.setAttribute("aria-selected", b === btn ? "true" : "false"); });
        if (window.BloodSFX) window.BloodSFX.detent();
        renderRankings();
        moveIndicator(btn.parentElement);
      });
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-chart]"), function (btn) {
      btn.addEventListener("click", function () {
        state.activeChart = btn.getAttribute("data-chart");
        Array.prototype.forEach.call(btn.parentElement.querySelectorAll("[data-chart]"), function (b) { b.setAttribute("aria-selected", b === btn ? "true" : "false"); });
        if (window.BloodSFX) window.BloodSFX.detent();
        renderChart();
        moveIndicator(btn.parentElement);
      });
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-radar]"), function (btn) {
      btn.addEventListener("click", function () {
        state.radarTab = btn.getAttribute("data-radar");
        state.radarLimit = 12;
        Array.prototype.forEach.call(btn.parentElement.querySelectorAll("[data-radar]"), function (b) { b.setAttribute("aria-selected", b === btn ? "true" : "false"); });
        if (window.BloodSFX) window.BloodSFX.detent();
        renderRadar();
        moveIndicator(btn.parentElement);
      });
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-fx]"), function (btn) {
      btn.addEventListener("click", function () {
        state.activeFx = btn.getAttribute("data-fx");
        Array.prototype.forEach.call(btn.parentElement.querySelectorAll("[data-fx]"), function (b) { b.setAttribute("aria-selected", b === btn ? "true" : "false"); });
        if (window.BloodSFX) window.BloodSFX.detent();
        renderEffectsDeck();
        moveIndicator(btn.parentElement);
      });
    });
  }

  function bindControls() {
    document.getElementById("fx-copy").addEventListener("click", function () { copyText(this, EFFECTS_DECK[state.activeFx].raw); });
    document.getElementById("data-copy").addEventListener("click", function () { copyText(this, document.getElementById("data-preview").dataset.raw || ""); });
    var submitCmd = document.getElementById("submit-cmd");
    var submitCopy = document.getElementById("submit-copy");
    if (submitCmd && submitCopy) {
      submitCopy.addEventListener("click", function () { copyText(submitCopy, submitCmd.textContent.trim()); });
    }
    var origin = siteOrigin();
    var storeImg = document.getElementById("store-badge-img");
    var storeDark = document.getElementById("store-badge-dark");
    var storeLight = document.getElementById("store-badge-light");
    var storeSnippet = document.getElementById("store-badge-snippet");
    var storeCopy = document.getElementById("store-badge-copy");
    function setStoreBadge(t) {
      if (!storeImg || !storeSnippet) return;
      var file = t === "light" ? "store-light.svg" : "store-dark.svg";
      storeImg.setAttribute("src", "./badge/" + file);
      if (storeDark) storeDark.setAttribute("aria-pressed", t === "dark" ? "true" : "false");
      if (storeLight) storeLight.setAttribute("aria-pressed", t === "light" ? "true" : "false");
      storeSnippet.textContent = "[![Discover on BloodBank](" + origin + "/badge/" + file + ")](" + origin + "/)";
    }
    if (storeDark && storeLight && storeCopy) {
      var initialStoreTheme = document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark";
      setStoreBadge(initialStoreTheme);
      storeDark.addEventListener("click", function () { setStoreBadge("dark"); });
      storeLight.addEventListener("click", function () { setStoreBadge("light"); });
      storeCopy.addEventListener("click", function () { copyText(storeCopy, storeSnippet.textContent.trim()); });
    }
    var badgeSnippet = document.getElementById("badge-snippet");
    var badgeCopy = document.getElementById("badge-copy");
    if (badgeSnippet && badgeCopy) {
      badgeSnippet.textContent = "[![Listed on BloodBank](" + origin + "/badge.svg)](" + origin + "/)";
      badgeCopy.addEventListener("click", function () { copyText(badgeCopy, badgeSnippet.textContent.trim()); });
    }
    document.getElementById("data-select").addEventListener("change", function (ev) { loadDataPreview(ev.target.value); });
    document.getElementById("sim-preset").addEventListener("change", function (ev) {
      var k = ev.target.value;
      if (k && Object.prototype.hasOwnProperty.call(SIM_PRESETS, k)) {
        state.simSelected = SIM_PRESETS[k].slice();
        if (transfuseRig) transfuseRig.setPreset(k);
        if (window.BloodSFX) window.BloodSFX.detent();
        renderTransfuseSim();
      }
      ev.target.value = "";
      syncDropdown(ev.target);
    });
    var radarSearch = document.getElementById("radar-search");
    if (radarSearch) {
      radarSearch.addEventListener("input", function (ev) { state.radarQuery = ev.target.value; state.radarLimit = 12; renderRadar(); });
    }
    var radarSort = document.getElementById("radar-sort");
    if (radarSort) {
      radarSort.addEventListener("change", function (ev) { state.radarSort = ev.target.value; state.radarLimit = 12; renderRadar(); });
    }
    var radarMore = document.getElementById("radar-more");
    if (radarMore) {
      radarMore.addEventListener("click", function () { state.radarLimit += 24; renderRadar(); });
    }
    document.getElementById("search-input").addEventListener("input", function (ev) { state.query = ev.target.value; syncUrl(); renderCatalog(); });
    document.getElementById("sort-select").addEventListener("change", function (ev) { state.sort = ev.target.value; renderCatalog(); });
    document.getElementById("category-select").addEventListener("change", function (ev) { state.category = ev.target.value; syncUrl(); renderCatalog(); });
    document.getElementById("official-only").addEventListener("change", function (ev) { state.officialOnly = ev.target.checked; syncUrl(); renderCatalog(); });
    document.getElementById("gui-only").addEventListener("change", function (ev) { state.guiOnly = ev.target.checked; syncUrl(); renderCatalog(); });
    document.getElementById("include-unknown").addEventListener("change", function (ev) { state.includeUnknown = ev.target.checked; renderCatalog(); });
    document.getElementById("clear-filters").addEventListener("click", function () {
      state.query = ""; state.sort = "relevance"; state.category = ""; state.platform = ""; state.need = [];
      state.officialOnly = false; state.guiOnly = false; state.includeUnknown = false;
      document.getElementById("search-input").value = "";
      document.getElementById("sort-select").value = "relevance";
      syncDropdown(document.getElementById("sort-select"));
      document.getElementById("official-only").checked = false;
      document.getElementById("gui-only").checked = false;
      document.getElementById("include-unknown").checked = false;
      syncUrl(); renderFilterControls(); renderCatalog();
    });
    document.getElementById("compare-open").addEventListener("click", showCompareTable);
    document.getElementById("compare-clear").addEventListener("click", function () { state.compare = []; renderCompare(); renderCatalog(); });
    document.getElementById("drawer-close").addEventListener("click", closeInspector);
    document.getElementById("drawer-backdrop").addEventListener("click", function (ev) { if (ev.target.id === "drawer-backdrop") closeInspector(); });
    document.getElementById("compare-close").addEventListener("click", closeCompareModal);
    document.getElementById("compare-backdrop").addEventListener("click", function (ev) { if (ev.target.id === "compare-backdrop") closeCompareModal(); });
    document.addEventListener("click", function () { closeAllDropdowns(null); });
    window.addEventListener("keydown", function (ev) { if (ev.key === "Escape") { closeInspector(); closeCompareModal(); closeAllDropdowns(null); } });
    window.addEventListener("resize", refreshAllIndicators);
  }

  function initScrollSpy() {
    if (!window.IntersectionObserver) return;
    var links = Array.prototype.slice.call(document.querySelectorAll('.bs-nav-links a[href^="#"]'));
    var map = {};
    links.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        links.forEach(function (a) { a.removeAttribute("aria-current"); });
        if (map[e.target.id]) map[e.target.id].setAttribute("aria-current", "true");
      });
    }, { rootMargin: "-25% 0px -65% 0px" });
    Object.keys(map).forEach(function (id) { var node = document.getElementById(id); if (node) io.observe(node); });
  }

  function loadRadarDeferred() {
    fetch("./api/v1/discovered.json")
      .then(function (r) { return r.json(); })
      .then(function (doc) {
        state.discoveredSnapshot = (doc && doc.snapshot) || "";
        state.discoveredMinPct = (doc && typeof doc.min_blood_pct === "number") ? doc.min_blood_pct : null;
        state.discovered = (doc && doc.items) || [];
        renderRadar();
      })
      .catch(function () {
        var cap = document.getElementById("radar-caption");
        if (cap) cap.textContent = "Radar unavailable.";
      });
  }

  function scheduleSecondaryData() {
    var run = function () {
      loadRadarDeferred();
      loadDataPreview("./llms.txt");
    };
    if (window.requestIdleCallback) window.requestIdleCallback(run, { timeout: 1200 });
    else window.setTimeout(run, 120);
  }

  function boot() {
    // Kick off the single minified bootstrap payload before canvas/DOM setup so data arrives ASAP.
    var bootReq = fetch("./api/v1/bootstrap.json").then(function (r) { return r.json(); });
    initTheme();
    initSfxToggle();
    initInkCanvas();
    restoreUrl();
    ["category-select", "sort-select", "radar-sort", "sim-preset", "data-select"].forEach(function (id) {
      enhanceSelect(document.getElementById(id));
    });
    bindTabs();
    bindControls();
    initScrollSpy();
    initTransfuseRig();
    initEffectsStage();
    renderEffectsDeck();
    refreshAllIndicators();

    bootReq.then(function (doc) {
      state.snapshot = doc.snapshot || "";
      state.apps = doc.apps || [];
      state.incumbents = doc.incumbents || [];
      state.features = doc.features || [];
      state.categories = doc.categories || [];
      state.orgs = doc.orgs || [];
      state.stats = doc.stats || null;
      state.rankings = doc.rankings || null;
      state.history = doc.history || null;
      renderKpis();
      renderRankings();
      renderChart();
      renderTransfuseSim();
      renderFilterControls();
      renderCatalog();
      renderCompare();
      refreshAllIndicators();
      if (state.initialApp) {
        var target = state.apps.find(function (a) { return a.id === state.initialApp; });
        if (target) openInspector(target);
      }
      scheduleSecondaryData();
    }).catch(function () {
      document.getElementById("result-count").textContent = "Unavailable";
      scheduleSecondaryData();
    });
  }

  boot();
})();
