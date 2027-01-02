/* BloodSFX: opt-in procedural Web Audio hardware synthesizer (zero assets, muted by default). */
(function (global) {
  "use strict";

  var KEY = "bloodbank:sfx";
  var enabled = false;
  var ctx = null;
  var master = null;
  var noiseBuf = null;

  try {
    enabled = localStorage.getItem(KEY) === "on";
  } catch (_) {}

  function ensureAudio() {
    if (!enabled) return null;
    try {
      if (!ctx) {
        var AudioCtor = global.AudioContext || global.webkitAudioContext;
        if (!AudioCtor) return null;
        ctx = new AudioCtor({ latencyHint: "interactive" });
        master = ctx.createGain();
        master.gain.value = 0.55;
        master.connect(ctx.destination);
      }
      if (ctx.state === "suspended" && typeof ctx.resume === "function") {
        ctx.resume().catch(function () {});
      }
      if (!noiseBuf) {
        var len = Math.floor(ctx.sampleRate * 0.08);
        noiseBuf = ctx.createBuffer(1, len, ctx.sampleRate);
        var data = noiseBuf.getChannelData(0);
        for (var i = 0; i < len; i++) data[i] = Math.random() * 2 - 1;
      }
      return ctx;
    } catch (_) {
      return null;
    }
  }

  function jitter() { return 0.94 + Math.random() * 0.12; }

  function burst(freq, q, peak, dur, filterType) {
    var ac = ensureAudio();
    if (!ac || !noiseBuf || !master) return;
    try {
      var now = ac.currentTime;
      var src = ac.createBufferSource();
      src.buffer = noiseBuf;
      var flt = ac.createBiquadFilter();
      flt.type = filterType || "bandpass";
      flt.frequency.setValueAtTime(freq * jitter(), now);
      flt.Q.setValueAtTime(q, now);
      var env = ac.createGain();
      env.gain.setValueAtTime(0.0001, now);
      env.gain.linearRampToValueAtTime(peak, now + 0.0025);
      env.gain.exponentialRampToValueAtTime(0.0001, now + Math.max(0.012, dur));
      src.connect(flt);
      flt.connect(env);
      env.connect(master);
      src.start(now);
      src.stop(now + Math.max(0.016, dur + 0.006));
    } catch (_) {}
  }

  function tone(fStart, fEnd, peak, dur, type) {
    var ac = ensureAudio();
    if (!ac || !master) return;
    try {
      var now = ac.currentTime;
      var j = jitter();
      var osc = ac.createOscillator();
      osc.type = type || "triangle";
      osc.frequency.setValueAtTime(fStart * j, now);
      osc.frequency.exponentialRampToValueAtTime(Math.max(30, fEnd * j), now + Math.max(0.015, dur));
      var env = ac.createGain();
      env.gain.setValueAtTime(0.0001, now);
      env.gain.linearRampToValueAtTime(peak, now + 0.0025);
      env.gain.exponentialRampToValueAtTime(0.0001, now + Math.max(0.015, dur));
      osc.connect(env);
      env.connect(master);
      osc.start(now);
      osc.stop(now + Math.max(0.02, dur + 0.008));
    } catch (_) {}
  }

  function setEnabled(next) {
    enabled = Boolean(next);
    try { localStorage.setItem(KEY, enabled ? "on" : "off"); } catch (_) {}
    if (enabled) ensureAudio();
    return enabled;
  }

  global.BloodSFX = {
    isEnabled: function () { return enabled; },
    setEnabled: setEnabled,
    toggle: function () { return setEnabled(!enabled); },
    snap: function () { burst(1750, 2.2, 0.72, 0.042, "bandpass"); tone(460, 140, 0.34, 0.055, "triangle"); },
    detent: function () { burst(2400, 3.8, 0.52, 0.028, "bandpass"); tone(1040, 560, 0.22, 0.036, "triangle"); },
    lock: function () { tone(1380, 820, 0.32, 0.075, "square"); tone(620, 340, 0.34, 0.09, "triangle"); burst(3000, 4.5, 0.36, 0.036, "highpass"); },
    thud: function () { tone(165, 52, 0.62, 0.11, "sine"); burst(340, 1.2, 0.40, 0.065, "lowpass"); },
    pulse: function () { burst(1500, 3.0, 0.48, 0.034, "bandpass"); tone(820, 480, 0.24, 0.042, "sine"); }
  };
})(window);
