/* BloodTransfuseRig: halftone rotary preset dial + analog replacement-ratio pressure gauge. */
(function (global) {
  "use strict";

  var STOPS = [
    { key: "clear", label: "off" },
    { key: "unix", label: "unix" },
    { key: "rust", label: "cli" },
    { key: "data-ai", label: "data" }
  ];
  var STOP_ANGLES = [-2.05, -0.68, 0.68, 2.05];

  function setupCanvas(canvas, w, h) {
    var dpr = Math.min(2.5, Math.max(2, global.devicePixelRatio || 1));
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    var ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, canvas.width / 2, canvas.height / 2);
    return ctx;
  }

  function mount(dialCanvas, gaugeCanvas, opts) {
    var fx = global.BloodSheetFX;
    if (!dialCanvas || !gaugeCanvas || !fx) return null;
    var DW = 104, DH = 104, GW = 132, GH = 74;
    var dCtx = setupCanvas(dialCanvas, DW, DH);
    var gCtx = setupCanvas(gaugeCanvas, GW, GH);

    var theme = document.documentElement.getAttribute("data-theme") || "dark";
    var idx = 0;
    var total = 0;
    var direct = 0;
    var dialSp = fx.makeSpring(STOP_ANGLES[0], 0.30, 0.24);
    var needleSp = fx.makeSpring(-1.18, 0.42, 0.28);
    var dragging = false;
    var dialPlate = null;

    function buildDialPlate() {
      var pal = fx.palette(theme);
      var ctx = fx.centeredTile(DW, DH, 2.5);
      var R = 36;
      ctx.beginPath();
      ctx.arc(0, 0, R, 0, fx.TAU);
      fx.shade(ctx, function (x, y) {
        var d = Math.hypot(x, y);
        var n = fx.lightDir(x, y) / (d || 1);
        if (d > R - 5.5) return fx.steel(n, (d - (R - 2.75)) / 2.75);
        return fx.unit(0.18 + 0.14 * n - 0.04 * (d / R));
      }, { bg: pal.plateBg, fg: pal.plateFg, step: 1.45, rx: 46, ry: 46, seed: 577 });
      fx.ring(ctx, 0, 0, R, pal.line, 1.1);
      fx.ring(ctx, 0, 0, R - 5.5, pal.muted, 0.7);
      STOP_ANGLES.forEach(function (ang) {
        ctx.save();
        ctx.rotate(ang);
        fx.disc(ctx, 0, -(R + 6.5), 2.1, pal.muted);
        ctx.restore();
      });
      dialPlate = ctx.canvas;
    }

    function drawDial() {
      var pal = fx.palette(theme);
      dCtx.clearRect(-DW / 2, -DH / 2, DW, DH);
      dCtx.drawImage(dialPlate, -DW / 2, -DH / 2, DW, DH);
      STOP_ANGLES.forEach(function (ang, i) {
        dCtx.save();
        dCtx.rotate(ang);
        fx.disc(dCtx, 0, -42.5, i === idx ? 2.6 : 1.7, i === idx ? pal.accent : pal.muted);
        dCtx.restore();
      });
      dCtx.save();
      dCtx.rotate(dialSp.x);
      fx.line(dCtx, 0, -7, 0, -27, pal.accent, 2.4);
      fx.disc(dCtx, 0, -27, 2.1, pal.plateFg);
      dCtx.restore();
      fx.disc(dCtx, 0, 0, 4.2, pal.plateBg);
      fx.ring(dCtx, 0, 0, 4.2, pal.line, 0.9);
      dCtx.fillStyle = pal.muted;
      dCtx.font = "600 9px ui-monospace, Menlo, monospace";
      dCtx.textAlign = "center";
      dCtx.fillText(STOPS[idx].label.toUpperCase(), 0, 46);
    }

    function drawGauge() {
      var pal = fx.palette(theme);
      gCtx.clearRect(-GW / 2, -GH / 2, GW, GH);
      gCtx.beginPath();
      gCtx.roundRect(-62, -33, 124, 66, 6);
      fx.shade(gCtx, function (x, y) {
        var n = fx.lightDir(x, y) / (Math.hypot(x, y) || 1);
        return fx.unit(0.10 + 0.08 * n);
      }, { bg: pal.plateBg, fg: pal.plateFg, step: 1.8, rx: 64, ry: 36, seed: 641 });
      fx.stroke(gCtx, pal.line, 1.0);

      var py = 22;
      gCtx.beginPath();
      gCtx.arc(0, py, 42, Math.PI + 0.36, -0.36, false);
      if (total === 0) gCtx.setLineDash([3, 3]);
      fx.stroke(gCtx, pal.muted, 1.2);
      gCtx.setLineDash([]);
      for (var t = 0; t <= 8; t++) {
        var a = -1.18 + (2.36 * t) / 8;
        gCtx.save();
        gCtx.translate(0, py);
        gCtx.rotate(a);
        fx.line(gCtx, 0, -40, 0, t % 4 === 0 ? -32 : -36, t >= 6 ? pal.accent : pal.plateFg, t % 4 === 0 ? 1.5 : 0.8);
        gCtx.restore();
      }
      gCtx.save();
      gCtx.translate(0, py);
      gCtx.rotate(needleSp.x);
      fx.line(gCtx, 0, 4, 0, -34, total > 0 ? pal.accent : pal.muted, 2.0);
      gCtx.restore();
      fx.disc(gCtx, 0, py, 4.0, pal.plateBg);
      fx.ring(gCtx, 0, py, 4.0, pal.plateFg, 1.0);
      gCtx.fillStyle = pal.muted;
      gCtx.font = "600 8.5px ui-monospace, Menlo, monospace";
      gCtx.textAlign = "center";
      gCtx.fillText(total > 0 ? Math.round((direct / total) * 100) + "% DIRECT" : "NO SAMPLE", 0, -20);
    }

    function selectStop(nextIdx, emit) {
      var clamped = Math.max(0, Math.min(STOPS.length - 1, nextIdx));
      var changed = clamped !== idx;
      idx = clamped;
      dialCanvas.setAttribute("aria-valuenow", String(idx));
      dialCanvas.setAttribute("aria-valuetext", STOPS[idx].label);
      if (fx.reducedMotion()) dialSp.step(STOP_ANGLES[idx], 0, true);
      drawDial();
      clock.wake();
      if (emit && changed) {
        if (global.BloodSFX) global.BloodSFX.detent();
        if (opts && opts.onPreset) opts.onPreset(STOPS[idx].key);
      }
    }

    function angleToStop(ev) {
      var r = dialCanvas.getBoundingClientRect();
      var ang = Math.atan2(ev.clientX - (r.left + r.width / 2), -(ev.clientY - (r.top + r.height / 2)));
      var best = 0, dist = Infinity;
      STOP_ANGLES.forEach(function (sa, i) {
        var d = Math.abs(ang - sa);
        if (d < dist) { dist = d; best = i; }
      });
      return best;
    }

    function onDown(ev) { dragging = true; selectStop(angleToStop(ev), true); }
    function onMove(ev) { if (dragging) selectStop(angleToStop(ev), true); }
    function onUp() { dragging = false; }
    function onKey(ev) {
      if (ev.key === "ArrowRight" || ev.key === "ArrowUp") { ev.preventDefault(); selectStop((idx + 1) % STOPS.length, true); }
      else if (ev.key === "ArrowLeft" || ev.key === "ArrowDown") { ev.preventDefault(); selectStop((idx + STOPS.length - 1) % STOPS.length, true); }
      else if (ev.key === "Home") { ev.preventDefault(); selectStop(0, true); }
      else if (ev.key === "End") { ev.preventDefault(); selectStop(STOPS.length - 1, true); }
      else if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); selectStop((idx + 1) % STOPS.length, true); }
    }

    dialCanvas.addEventListener("pointerdown", onDown);
    global.addEventListener("pointermove", onMove);
    global.addEventListener("pointerup", onUp);
    dialCanvas.addEventListener("keydown", onKey);

    var clock = fx.simClock(dialCanvas, function (dt) {
      var reduced = fx.reducedMotion();
      var targetDial = STOP_ANGLES[idx];
      var targetAng = total > 0 ? -1.18 + 2.36 * (direct / total) : -1.18;
      dialSp.step(targetDial, dt, reduced);
      needleSp.step(targetAng, dt, reduced);
      drawDial();
      drawGauge();
      return !reduced && (dialSp.x !== targetDial || needleSp.x !== targetAng);
    });

    buildDialPlate();
    drawDial();
    drawGauge();

    return {
      setRatio: function (dCount, tCount) {
        direct = dCount || 0;
        total = tCount || 0;
        var targetAng = total > 0 ? -1.18 + 2.36 * (direct / total) : -1.18;
        if (fx.reducedMotion()) needleSp.step(targetAng, 0, true);
        drawGauge();
        clock.wake();
      },
      setPreset: function (key) {
        var found = STOPS.findIndex(function (s) { return s.key === key; });
        if (found !== -1) selectStop(found, false);
      },
      refreshTheme: function () {
        theme = document.documentElement.getAttribute("data-theme") || "dark";
        buildDialPlate();
        drawDial();
        drawGauge();
      },
      dispose: function () {
        clock.dispose();
        dialCanvas.removeEventListener("pointerdown", onDown);
        global.removeEventListener("pointermove", onMove);
        global.removeEventListener("pointerup", onUp);
        dialCanvas.removeEventListener("keydown", onKey);
      }
    };
  }

  global.BloodTransfuseRig = { mount: mount };
})(window);
