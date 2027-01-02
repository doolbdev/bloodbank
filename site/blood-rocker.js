/* BloodRocker: compact halftone monochrome rocker switch synced with site theme. */
(function (global) {
  "use strict";

  function mount(canvas, initialTheme) {
    var fx = global.BloodSheetFX;
    if (!canvas || !fx) return null;
    var W = 44, H = 22;
    var dpr = Math.min(2.5, Math.max(2, global.devicePixelRatio || 1));
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    var ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, canvas.width / 2, canvas.height / 2);

    var theme = initialTheme === "light" ? "light" : "dark";
    var target = theme === "light" ? 1 : -1;
    var sp = fx.makeSpring(target, 0.26, 0.22);

    function draw() {
      var pal = fx.palette(theme);
      var pos = sp.x;
      ctx.clearRect(-W / 2, -H / 2, W, H);

      /* Outer recessed housing */
      ctx.beginPath();
      ctx.roundRect(-20, -9, 40, 18, 4);
      ctx.fillStyle = pal.outlineBg;
      ctx.fill();
      fx.stroke(ctx, pal.line, 1.1);

      /* Halftone rocker bezel shadow */
      ctx.save();
      ctx.beginPath();
      ctx.roundRect(-17.5, -6.5, 35, 13, 3);
      ctx.clip();
      ctx.fillStyle = pal.plateBg;
      ctx.fillRect(-18, -7, 36, 14);
      fx.screen(ctx, 18, 7, function (x, y) {
        var side = pos >= 0 ? x / 18 : -x / 18;
        return fx.unit(0.18 + 0.34 * side - Math.abs(y) * 0.02);
      }, 1.5, pal.plateFg);
      ctx.restore();

      /* Sliding/flipping actuator key */
      var kx = pos * 7.5;
      ctx.beginPath();
      ctx.roundRect(kx - 10, -6.5, 20, 13, 2.5);
      fx.shade(ctx, function (x, y) {
        var n = fx.lightDir(x - kx, y) / 14;
        return fx.unit(0.28 + 0.36 * n);
      }, { bg: pal.plateBg, fg: pal.plateFg, step: 1.4, rx: 22, ry: 12, seed: 211 });
      fx.stroke(ctx, pal.line, 0.9);

      /* Center grip ridge + crimson indicator dot */
      fx.line(ctx, kx, -3.5, kx, 3.5, pal.muted, 0.9);
      fx.disc(ctx, pos >= 0 ? 14.5 : -14.5, 0, 1.9, pal.accent);
    }

    var clock = fx.simClock(canvas, function (dt) {
      var reduced = fx.reducedMotion();
      var prev = sp.x;
      sp.step(target, dt, reduced);
      draw();
      return !reduced && sp.x !== prev;
    });

    draw();
    return {
      setTheme: function (next) {
        theme = next === "light" ? "light" : "dark";
        target = theme === "light" ? 1 : -1;
        if (fx.reducedMotion()) { sp.step(target, 0, true); draw(); }
        else { draw(); clock.wake(); }
      },
      refreshTheme: function () { draw(); },
      dispose: function () { clock.dispose(); }
    };
  }

  global.BloodRocker = { mount: mount };
})(window);
