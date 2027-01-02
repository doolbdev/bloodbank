/* BloodVial: halftone/glass/steel specimen vial displaying verified blood_pct inside the drawer. */
(function (global) {
  "use strict";

  function mount(canvas, bloodPct) {
    var fx = global.BloodSheetFX;
    if (!canvas || !fx) return null;
    var W = 52, H = 56;
    var dpr = Math.min(2.5, Math.max(2, global.devicePixelRatio || 1));
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    var ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, canvas.width / 2, canvas.height / 2);

    var measured = typeof bloodPct === "number" && isFinite(bloodPct);
    var pct = measured ? fx.unit(bloodPct / 100) : 0;
    var levelSp = fx.makeSpring(0, 0.56, 0.24);
    var sloshSp = fx.makeSpring(0, 0.62, 0.58);
    var sloshTarget = 0;
    var theme = document.documentElement.getAttribute("data-theme") || "dark";

    function draw() {
      var pal = fx.palette(theme);
      ctx.clearRect(-W / 2, -H / 2, W, H);

      /* Steel stopper */
      ctx.beginPath();
      ctx.roundRect(-8.5, -24, 17, 6.5, 2);
      fx.shade(ctx, function (x, y) {
        return fx.steel(fx.lightDir(x, y) / (Math.hypot(x, y) || 1), x / 9);
      }, { bg: pal.plateBg, fg: pal.plateFg, step: 1.4, rx: 10, ry: 5, seed: 307 });
      fx.stroke(ctx, pal.line, 0.9);

      /* Glass vial silhouette */
      ctx.save();
      ctx.beginPath();
      ctx.roundRect(-12, -17.5, 24, 39, [2, 2, 10, 10]);
      ctx.fillStyle = pal.outlineBg;
      ctx.fill();
      ctx.clip();

      if (measured) {
        var fillH = Math.max(2, levelSp.x * 35);
        var topY = 20.5 - fillH;
        var tilt = sloshSp.x * 3.4;
        ctx.beginPath();
        ctx.moveTo(-14, 24);
        ctx.lineTo(-14, topY + tilt);
        ctx.quadraticCurveTo(0, topY - tilt * 0.7, 14, topY - tilt);
        ctx.lineTo(14, 24);
        ctx.closePath();
        ctx.fillStyle = pal.accent;
        ctx.fill();
        /* Subtle halftone texture over liquid */
        ctx.save();
        ctx.clip();
        fx.screen(ctx, 14, 22, function (x, y) {
          return y > topY ? fx.unit(0.16 + 0.16 * (x / 14)) : 0;
        }, 2.1, pal.plateFg);
        ctx.restore();
        /* Meniscus highlight */
        fx.line(ctx, -11, topY + tilt * 0.8, 11, topY - tilt * 0.8, pal.plateFg, 1.0);
      }

      /* Calibration ticks (dashed when unmeasured) */
      for (var i = 1; i <= 3; i++) {
        var gy = 20.5 - (35 * i) / 4;
        if (!measured) ctx.setLineDash([2.2, 2.2]);
        fx.line(ctx, -9.5, gy, measured ? -4.5 : 9.5, gy, measured ? pal.plateFg : pal.muted, 0.8);
      }
      ctx.setLineDash([]);
      /* Left specular glass streak */
      fx.line(ctx, -8.5, -14, -8.5, 13, pal.plateFg, 1.0);
      ctx.restore();

      ctx.beginPath();
      ctx.roundRect(-12, -17.5, 24, 39, [2, 2, 10, 10]);
      if (!measured) ctx.setLineDash([3, 2.5]);
      fx.stroke(ctx, measured ? pal.line : pal.muted, 1.15);
      ctx.setLineDash([]);
    }

    var clock = fx.simClock(canvas, function (dt) {
      var reduced = fx.reducedMotion();
      var l0 = levelSp.x, s0 = sloshSp.x;
      levelSp.step(pct, dt, reduced);
      sloshSp.step(sloshTarget, dt, reduced);
      if (Math.abs(sloshSp.x - sloshTarget) < 0.08 && sloshTarget !== 0) sloshTarget = 0;
      draw();
      return !reduced && (levelSp.x !== l0 || sloshSp.x !== s0 || sloshTarget !== 0);
    });

    function nudge(withSound) {
      if (fx.reducedMotion() || !measured) return;
      sloshTarget = 0.85;
      if (withSound && global.BloodSFX) global.BloodSFX.thud();
      clock.wake();
    }

    function onHover() { nudge(false); }
    function onClick() { nudge(true); }

    canvas.addEventListener("pointerenter", onHover);
    canvas.addEventListener("click", onClick);
    if (fx.reducedMotion()) levelSp.step(pct, 0, true);
    draw();
    if (!fx.reducedMotion() && measured) { sloshTarget = 0.7; clock.wake(); }

    return {
      refreshTheme: function () {
        theme = document.documentElement.getAttribute("data-theme") || "dark";
        draw();
      },
      dispose: function () {
        clock.dispose();
        canvas.removeEventListener("pointerenter", onHover);
        canvas.removeEventListener("click", onClick);
      }
    };
  }

  global.BloodVial = { mount: mount };
})(window);
