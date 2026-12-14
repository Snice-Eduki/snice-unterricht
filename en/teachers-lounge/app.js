/* Lehrerzimmer / Teachers' Lounge - alles lokal im Browser, keine Anmeldung */
(function () {
  "use strict";
  var P = window.PAGE, U = P.ui, D = P.data, $ = document.getElementById("app");
  var rnd = function (n) { return Math.floor(Math.random() * n); };
  var pick = function (a) { return a[rnd(a.length)]; };
  var el = function (tag, cls, txt) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (txt !== undefined) e.textContent = txt;
    return e;
  };
  var btn = function (label, cls, fn) {
    var b = el("button", cls || "btn", label);
    b.type = "button";
    b.addEventListener("click", fn);
    return b;
  };
  var clear = function (n) { while (n.firstChild) n.removeChild(n.firstChild); };
  var baseUrl = location.href.split("#")[0];
  var hashNum = function (len) {
    var m = /^#r=(\d{1,4})$/.exec(location.hash);
    return m && +m[1] < len ? +m[1] : null;
  };

  /* ---------- Teilen ---------- */
  function toast(msg) {
    var t = el("div", "toast", msg);
    t.setAttribute("role", "status");
    document.body.appendChild(t);
    setTimeout(function () { t.remove(); }, 2200);
  }
  function copy(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { toast(U.copied); }, function () { window.prompt(U.shareLink, text); });
    } else window.prompt(U.shareLink, text);
  }
  function wrap(ctx, text, maxW) {
    var out = [], line = "";
    String(text).replace(/(\S{4,}-)(?=\S{4,})/g, "$1\u0001 ").split(" ").forEach(function (w) {
      var glue = line.slice(-1) === "\u0001";
      var t = line ? line + (glue ? "" : " ") + w : w;
      t = t.replace(/\u0001(?!$)/g, "");
      if (ctx.measureText(t.replace("\u0001", "")).width > maxW && line) { out.push(line.replace("\u0001", "")); line = w; } else line = t;
    });
    if (line) out.push(line.replace("\u0001", ""));
    return out;
  }
  var FONT = "system-ui,-apple-system,'Segoe UI',Roboto,sans-serif";
  /* Karte 1080x1350: {head, lines:[{t,size,bold,color}], grid:{cells,marked}} */
  function card(spec) {
    var c = document.createElement("canvas");
    c.width = 1080; c.height = 1350;
    var x = c.getContext("2d");
    x.fillStyle = "#2f5d50"; x.fillRect(0, 0, 1080, 1350);
    x.fillStyle = "#fffaf0"; x.fillRect(48, 48, 984, 1254);
    x.textAlign = "center"; x.textBaseline = "top";
    x.fillStyle = "#2f5d50"; x.font = "700 40px " + FONT;
    x.fillText(U.brand.toUpperCase(), 540, 96);
    var y = 170;
    x.font = "800 62px " + FONT; x.fillStyle = "#1d1d1f";
    wrap(x, spec.head, 900).forEach(function (l) { x.fillText(l, 540, y); y += 76; });
    y += 30;
    if (spec.grid) {
      var s = Math.min(180, Math.floor((1204 - y) / 5)), gx = (1080 - 5 * s + 8) / 2, gy = y;
      spec.grid.cells.forEach(function (t, i) {
        var cx = gx + (i % 5) * s, cy = gy + Math.floor(i / 5) * s;
        x.fillStyle = spec.grid.marked[i] ? "#f6c453" : "#ffffff"; x.fillRect(cx, cy, s - 8, s - 8);
        x.strokeStyle = "#2f5d50"; x.lineWidth = 3; x.strokeRect(cx, cy, s - 8, s - 8);
        x.fillStyle = "#1d1d1f";
        var size = 30, ls;
        do {
          x.font = "600 " + size + "px " + FONT;
          ls = wrap(x, t, s - 24);
          if (ls.length * (size + 4) <= s - 24 && ls.every(function (l) { return x.measureText(l).width <= s - 18; })) break;
          size -= 1;
        } while (size > 14);
        var ty = cy + (s - 8 - ls.length * (size + 4)) / 2;
        ls.forEach(function (l) { x.fillText(l, cx + (s - 8) / 2, ty); ty += size + 4; });
      });
    } else {
      /* Schrift verkleinern, bis alles in den Kasten passt */
      var k = 1, blocks, h;
      do {
        blocks = []; h = 0;
        spec.lines.forEach(function (ln) {
          var size = Math.round((ln.size || 48) * k);
          x.font = (ln.bold ? "800 " : "500 ") + size + "px " + FONT;
          var ls = wrap(x, ln.t, 880);
          blocks.push({ ls: ls, size: size, bold: ln.bold, color: ln.color });
          h += ls.length * size * 1.28 + 30;
        });
        k -= 0.05;
      } while (h > 1180 - y && k > 0.4);
      y += Math.max(0, (1180 - y - h) / 2);
      blocks.forEach(function (b) {
        x.font = (b.bold ? "800 " : "500 ") + b.size + "px " + FONT;
        x.fillStyle = b.color || "#1d1d1f";
        b.ls.forEach(function (l) { x.fillText(l, 540, y); y += b.size * 1.28; });
        y += 30;
      });
    }
    x.fillStyle = "#2f5d50"; x.font = "700 34px " + FONT;
    x.fillText(P.short, 540, 1234);
    return c;
  }
  function shareBar(spec, text, url) {
    url = url || baseUrl;
    var bar = el("div", "sharebar"), file = null;
    var canvas = card(spec);
    canvas.toBlob(function (b) {
      if (b && window.File) file = new File([b], P.slug + ".png", { type: "image/png" });
    }, "image/png");
    var save = function () {
      var a = el("a");
      a.href = canvas.toDataURL("image/png"); a.download = P.slug + ".png";
      document.body.appendChild(a); a.click(); a.remove();
    };
    bar.appendChild(btn(U.share, "btn primary", function () {
      var data = { title: document.title, text: text, url: url };
      if (file && navigator.canShare && navigator.canShare({ files: [file] })) data = { files: [file], text: text + " " + url };
      if (navigator.share) navigator.share(data).catch(function (e) { if (e.name !== "AbortError") copy(text + " " + url); });
      else copy(text + " " + url);
    }));
    bar.appendChild(btn(U.save, "btn", save));
    bar.appendChild(btn(U.shareLink, "btn", function () { copy(url); }));
    return bar;
  }
  function result(box, spec, shareText, url, againLabel, againFn) {
    clear(box);
    box.appendChild(shareBar(spec, shareText, url));
    if (againFn) box.appendChild(btn(againLabel || U.again, "btn ghost", againFn));
  }
  function show(node) { node.scrollIntoView({ behavior: "smooth", block: "nearest" }); }

  var E = {};

  /* ---------- Kopierer-Orakel und Ausreden ---------- */
  E.oracle = function () {
    var out = el("p", "big card"), share = el("div"), i = null;
    var go = function (n, animate) {
      i = n; clear(share);
      var done = function () {
        out.textContent = D.lines[i];
        b.disabled = false; b.textContent = D.btn;
        result(share, { head: D.resultTitle, lines: [{ t: D.lines[i], size: 64, bold: true }] }, D.resultTitle + ": " + D.lines[i], baseUrl + "#r=" + i);
        show(share);
      };
      if (!animate) return done();
      b.disabled = true; out.hidden = false; out.textContent = D.warm; out.classList.add("warm");
      setTimeout(function () { out.classList.remove("warm"); done(); }, 1100);
    };
    var b = btn(D.btn, "btn primary huge green", function () {
      var n; do { n = rnd(D.lines.length); } while (n === i);
      out.hidden = false; go(n, true);
    });
    out.hidden = true;
    $.append(b, out, share);
    var h = hashNum(D.lines.length);
    if (h !== null) { out.hidden = false; go(h, false); }
  };
  E.excuse = function () {
    var out = el("p", "big card"), share = el("div"), last = -1;
    var total = D.because.length * D.extra.length;
    var go = function (n) {
      last = n;
      var a = D.because[n % D.because.length], e = D.extra[Math.floor(n / D.because.length)];
      var text = D.start + a + ". " + e;
      out.hidden = false; out.textContent = text;
      result(share, { head: D.resultTitle, lines: [{ t: text, size: 58, bold: true }] }, text, baseUrl + "#r=" + n);
    };
    out.hidden = true;
    $.append(btn(D.btn, "btn primary huge", function () {
      var n; do { n = rnd(total); } while (n === last);
      go(n); show(share);
    }), out, share);
    var h = hashNum(total);
    if (h !== null) go(h);
  };

  /* ---------- Uebersetzer ---------- */
  E.translator = function () {
    var list = el("div", "list"), out = el("div", "card"), share = el("div");
    out.hidden = true;
    var go = function (i) {
      var s = D.pairs[i][0], m = D.pairs[i][1];
      clear(out); out.hidden = false;
      out.append(el("small", "", D.said), el("p", "quote", s), el("small", "", D.meant), el("p", "big", m));
      result(share, { head: D.resultTitle, lines: [{ t: s, size: 50, color: "#6b6b70" }, { t: m, size: 62, bold: true }] }, s + " → " + m, baseUrl + "#r=" + i);
      Array.prototype.forEach.call(list.children, function (c, j) { c.classList.toggle("sel", i === j); });
    };
    D.pairs.forEach(function (p, i) { list.appendChild(btn(p[0], "opt", function () { go(i); show(share); })); });
    $.append(out, share, list);
    var h = hashNum(D.pairs.length);
    if (h !== null) go(h);
  };

  /* ---------- Bingo ---------- */
  E.bingo = function () {
    var grid = el("div", "bingo"), msg = el("p", "big center"), share = el("div");
    var lines = [];
    for (var r = 0; r < 5; r++) {
      lines.push([0, 1, 2, 3, 4].map(function (c) { return r * 5 + c; }));
      lines.push([0, 1, 2, 3, 4].map(function (c) { return c * 5 + r; }));
    }
    lines.push([0, 6, 12, 18, 24], [4, 8, 12, 16, 20]);
    var cells, marked;
    var update = function () {
      var won = lines.some(function (l) { return l.every(function (i) { return marked[i]; }); });
      msg.textContent = won ? D.won : "";
      var n = marked.filter(Boolean).length;
      clear(share);
      share.appendChild(shareBar({ head: D.resultTitle + (won ? ": " + D.won : ""), grid: { cells: cells, marked: marked.slice() } },
        D.resultTitle + (won ? ": " + D.won : " (" + n + "/25)")));
    };
    var deal = function () {
      var pool = D.cells.slice();
      for (var i = pool.length - 1; i > 0; i--) { var j = rnd(i + 1), t = pool[i]; pool[i] = pool[j]; pool[j] = t; }
      cells = pool.slice(0, 24); cells.splice(12, 0, D.free);
      marked = cells.map(function (_, i) { return i === 12; });
      clear(grid);
      cells.forEach(function (t, i) {
        var b = btn(t, "cell" + (i === 12 ? " on" : ""), function () {
          if (i === 12) return;
          marked[i] = !marked[i];
          b.classList.toggle("on", marked[i]);
          b.setAttribute("aria-pressed", marked[i]);
          update();
        });
        b.setAttribute("aria-pressed", i === 12);
        grid.appendChild(b);
      });
      update();
    };
    $.append(grid, msg, share, btn(D.btn, "btn ghost", deal));
    deal();
  };

  /* ---------- Lehrertyp-Test ---------- */
  E.test = function () {
    var box = el("div"), share = el("div");
    var finish = function (t) {
      clear(box);
      var ty = D.types[t];
      var c = el("div", "card");
      c.append(el("p", "big", ty[0]), el("p", "", ty[1]));
      box.appendChild(c);
      result(share, { head: D.resultTitle, lines: [{ t: ty[0], size: 76, bold: true, color: "#2f5d50" }, { t: ty[1], size: 48 }] },
        D.resultTitle + ": " + ty[0], baseUrl + "#r=" + t, U.again, start);
      show(box);
    };
    var ask = function (i, score) {
      clear(box); clear(share);
      var q = D.questions[i];
      box.append(el("p", "count", (i + 1) + " / " + D.questions.length), el("h2", "", q[0]));
      q[1].forEach(function (a, k) {
        box.appendChild(btn(a, "opt", function () {
          score[k]++;
          if (i + 1 < D.questions.length) return ask(i + 1, score);
          var max = Math.max.apply(null, score), best = [];
          score.forEach(function (v, n) { if (v === max) best.push(n); });
          finish(best.indexOf(k) >= 0 ? k : best[0]);
        }));
      });
    };
    var start = function () { history.replaceState(null, "", baseUrl); ask(0, [0, 0, 0, 0]); };
    $.append(box, share);
    var h = hashNum(D.types.length);
    if (h !== null) finish(h); else box.appendChild(btn(D.start, "btn primary huge", start));
  };

  /* ---------- Korrektur-Tacho ---------- */
  E.grading = function () {
    var stats = el("div", "stats"), t = el("div"), n = el("div"), area = el("div"), share = el("div");
    stats.append(t, n);
    var count = 0, end = 0, timer = null, nextInt = 0, blocked = false;
    var paint = function (left) { t.textContent = D.time + ": " + left + " s"; n.textContent = D.count + ": " + count; };
    var finish = function () {
      clearInterval(timer); clear(area);
      var v = D.verdicts.filter(function (x) { return count < x[0]; })[0][1];
      var c = el("div", "card");
      c.append(el("p", "huge-num", String(count)), el("p", "center", D.unit), el("p", "big", v));
      area.appendChild(c);
      result(share, { head: D.resultTitle, lines: [{ t: String(count), size: 220, bold: true, color: "#c0392b" }, { t: D.unit, size: 48 }, { t: v, size: 48, bold: true }] },
        D.resultTitle + ": " + count + " " + D.unit, null, U.again, start);
      paint(0); show(area);
    };
    var start = function () {
      clear(area); clear(share);
      count = 0; blocked = false; end = Date.now() + 20000; nextInt = 8 + rnd(6);
      var tap = btn(D.tap, "btn primary huge tap", function () {
        if (blocked || Date.now() >= end) return;
        count++; paint(Math.ceil((end - Date.now()) / 1000));
        if (count >= nextInt) {
          blocked = true; nextInt += 10 + rnd(10);
          var it = pick(D.interrupts), box = el("div", "interrupt");
          box.append(el("p", "big", it[0]), btn(it[1], "btn", function () { blocked = false; box.remove(); tap.hidden = false; }));
          tap.hidden = true; area.appendChild(box);
        }
      });
      area.appendChild(tap); paint(20);
      clearInterval(timer);
      timer = setInterval(function () {
        var left = Math.ceil((end - Date.now()) / 1000);
        if (left <= 0) finish(); else paint(left);
      }, 200);
    };
    paint(20);
    area.appendChild(btn(D.start, "btn primary huge", start));
    $.append(stats, area, share);
  };

  /* ---------- Pausenaufsicht ---------- */
  E.quiz = function () {
    var box = el("div"), share = el("div");
    var finish = function (score) {
      clear(box);
      var max = D.questions.length * 2;
      var v = D.verdicts.filter(function (x) { return score < x[0]; })[0][1];
      var c = el("div", "card");
      c.append(el("p", "huge-num", score + " / " + max), el("p", "center", D.score), el("p", "big", v));
      box.appendChild(c);
      result(share, { head: D.resultTitle, lines: [{ t: score + " / " + max, size: 170, bold: true, color: "#2f5d50" }, { t: D.score, size: 48 }, { t: v, size: 52, bold: true }] },
        D.resultTitle + ": " + score + "/" + max + " " + D.score, null, U.again, function () { ask(0, 0); });
      show(box);
    };
    var ask = function (i, score) {
      clear(box); clear(share);
      var q = D.questions[i];
      var opts = q[1].slice().sort(function () { return Math.random() - 0.5; });
      var fb = el("div");
      box.append(el("p", "count", (i + 1) + " / " + D.questions.length), el("h2", "", q[0]));
      var bs = opts.map(function (o) {
        var b = btn(o[0], "opt", function () {
          bs.forEach(function (x, j) { x.disabled = true; if (opts[j][1] === 2) x.classList.add("right"); });
          if (o[1] < 2) b.classList.add("sel");
          fb.append(el("p", "card", "+" + o[1] + " · " + q[2]),
            btn(D.next, "btn primary", function () { if (i + 1 < D.questions.length) ask(i + 1, score + o[1]); else finish(score + o[1]); }));
          show(fb);
        });
        box.appendChild(b);
        return b;
      });
      box.appendChild(fb);
    };
    $.append(box, share);
    box.appendChild(btn(D.start, "btn primary huge", function () { ask(0, 0); }));
  };

  /* ---------- Urkunde ---------- */
  E.cert = function () {
    var name = el("input"), list = el("div"), out = el("div", "card cert"), share = el("div"), sel = 0;
    name.type = "text"; name.maxLength = 30; name.placeholder = D.namePh; name.id = "n";
    D.awards.forEach(function (a, i) {
      var o = btn(a, "opt" + (i === 0 ? " sel" : ""), function () {
        sel = i;
        Array.prototype.forEach.call(list.children, function (c, j) { c.classList.toggle("sel", i === j); c.setAttribute("aria-pressed", i === j); });
      });
      o.setAttribute("aria-pressed", i === 0);
      list.appendChild(o);
    });
    var l1 = el("label", "", D.name);
    l1.htmlFor = "n";
    out.hidden = true;
    var go = function () {
      var who = name.value.trim() || D.anon, what = D.awards[sel];
      clear(out); out.hidden = false;
      out.append(el("p", "cert-head", "🏆 " + D.head), el("p", "", D["for"]), el("p", "big", who), el("p", "", D.reason), el("p", "big", what), el("small", "", D.sign));
      result(share, { head: D.head, lines: [{ t: "🏆", size: 140 }, { t: D["for"], size: 44 }, { t: who, size: 80, bold: true, color: "#2f5d50" }, { t: D.reason, size: 40 }, { t: what, size: 52, bold: true }, { t: D.sign, size: 36, color: "#6b6b70" }] },
        D.head + " " + D["for"] + " " + who + ", " + D.reason + " " + what, null);
      show(out);
    };
    $.append(l1, name, el("p", "label", D.what), list, btn(D.btn, "btn primary huge", go), out, share);
  };

  /* ---------- Vertretungs-Roulette ---------- */
  E.roulette = function () {
    var wrapEl = el("div", "reels"), share = el("div"), vals = [], cur = [0, 0, 0, 0, 0];
    D.reels.forEach(function (r, i) {
      var row = el("div", "reel");
      var v = el("strong", "", "?");
      row.append(el("small", "", D.labels[i]), v);
      wrapEl.appendChild(row); vals.push(v);
    });
    var base = [1];
    D.reels.forEach(function (r) { base.push(base[base.length - 1] * r.length); });
    var finish = function () {
      var n = 0, parts = [];
      cur.forEach(function (c, i) { n += c * base[i]; vals[i].textContent = D.reels[i][c]; parts.push(D.labels[i] + ": " + D.reels[i][c]); });
      b.disabled = false;
      result(share, { head: D.resultTitle, lines: parts.map(function (p) { return { t: p, size: 48, bold: true }; }) },
        D.resultTitle + " – " + parts.join(", "), baseUrl + "#h=" + n);
    };
    var b = btn(D.btn, "btn primary huge", function () {
      b.disabled = true; clear(share);
      var steps = 0;
      var tick = setInterval(function () {
        D.reels.forEach(function (r, i) { if (steps < 8 + i * 3) { cur[i] = rnd(r.length); vals[i].textContent = r[cur[i]]; } });
        if (++steps >= 8 + 4 * 3) { clearInterval(tick); finish(); show(share); }
      }, 90);
    });
    $.append(wrapEl, b, share);
    var m = /^#h=(\d{1,7})$/.exec(location.hash);
    if (m && +m[1] < base[5]) {
      var n = +m[1];
      cur = D.reels.map(function (r) { var c = n % r.length; n = Math.floor(n / r.length); return c; });
      finish();
    }
  };

  /* ---------- Klassenzimmer-Simulator ---------- */
  E.sim = function () {
    var val = {}, wasp = false, running = false, ctx = null, master = null, soundOn = true;
    var slot = 0, timers = [], t0 = 0, sum = 0, samples = 0, step = 0;
    var scene = el("div", "scene"), teacher = el("div", "teacher"), kids = el("div", "kids"), layer = el("div", "layer");
    var meters = el("div", "meters"), bars = {};
    var KIDS = ["🧒", "👧", "👦", "🧒🏽", "👧🏿", "👦🏼", "🧒🏾", "👧🏽", "👦🏻", "🧒🏻", "👧🏼", "👦🏾"];
    KIDS.forEach(function (k) { kids.appendChild(el("span", "kid", k)); });
    var tFace = el("span", "", "🧑‍🏫");
    var mood = el("span", "mood", "🙂");
    teacher.append(tFace, mood, el("small", "", D.teacher));
    var clock = el("div", "clock", "0:45");
    scene.append(clock, teacher, kids, layer);
    [["lesson", D.lesson], ["noise", D.noise], ["nerves", D.nerves]].forEach(function (m) {
      var row = el("div", "meter"), i = el("i");
      var bar = el("div", "bar"); bar.appendChild(i);
      row.append(el("span", "", m[1]), bar);
      meters.appendChild(row); bars[m[0]] = i;
    });
    var chaos = function () {
      var w = { hour: 0.16, holiday: 0.24, sugar: 0.2, weather: 0.16, moon: 0.1 }, c = 0;
      D.sliders.forEach(function (s) {
        var k = s[0], f = val[k] / (s[3].length - 1);
        if (w[k]) c += w[k] * f;
        if (k === "coffee") c += 0.14 * (1 - f);
      });
      if (wasp) c += 0.3;
      return Math.min(1, c);
    };
    var meter = function (c) {
      bars.lesson.style.width = Math.round((1 - c) * 100) + "%";
      bars.noise.style.width = Math.round(8 + c * 92) + "%";
      var coffee = val.coffee / 4;
      var nerves = Math.max(0.04, Math.min(1, 1 - c * 0.85 + coffee * 0.1));
      bars.nerves.style.width = Math.round(nerves * 100) + "%";
      mood.textContent = c < 0.2 ? "🙂" : c < 0.4 ? "😐" : c < 0.6 ? "😅" : c < 0.8 ? "😵‍💫" : "🫠";
      scene.style.setProperty("--amp", (running ? 1 + c * 17 : 0) + "px");
      scene.style.setProperty("--spd", (1.6 - c * 1.3).toFixed(2) + "s");
      scene.classList.toggle("run", running);
    };
    /* --- Ton (WebAudio, alles erzeugt) --- */
    var noiseBuf;
    function audioInit() {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!ctx) {
        ctx = new AC();
        master = ctx.createGain();
        master.connect(ctx.destination);
        noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
        var d = noiseBuf.getChannelData(0);
        for (var i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      }
      ctx.resume();
      master.gain.value = soundOn ? 0.8 : 0;
    }
    function tone(f, dur, type, vol, glide, delay) {
      if (!ctx) return;
      var t = ctx.currentTime + (delay || 0), o = ctx.createOscillator(), g = ctx.createGain();
      o.type = type; o.frequency.setValueAtTime(f, t);
      if (glide) o.frequency.exponentialRampToValueAtTime(glide, t + dur);
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(vol, t + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g); g.connect(master); o.start(t); o.stop(t + dur + 0.05);
    }
    function hiss(freq, q, dur, vol) {
      if (!ctx) return;
      var t = ctx.currentTime, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      s.buffer = noiseBuf; f.type = "bandpass"; f.frequency.value = freq; f.Q.value = q;
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(vol, t + dur * 0.3);
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      s.connect(f); f.connect(g); g.connect(master); s.start(t, Math.random() * 0.5, dur);
    }
    /* eigene kleine Melodie (Halbtoene ueber C4) */
    var TUNE = [0, 4, 7, 4, 9, 7, 4, null, 5, 9, 12, 9, 7, 4, 2, null, 0, 4, 7, 12, 11, 7, 9, null, 5, 4, 2, 7, 0, null, null, null];
    function beat() {
      var c = chaos(), n = TUNE[step % TUNE.length];
      step++;
      if (n !== null && Math.random() > c * 0.25) {
        var detune = (Math.random() - 0.5) * c * c * 3.5;
        tone(261.63 * Math.pow(2, (n + detune) / 12), 0.34, c > 0.6 ? "sawtooth" : "triangle", c > 0.6 ? 0.07 : 0.16);
      }
      hiss(500 + rnd(500), 0.8, 0.5, 0.02 + c * 0.22);                       /* Gemurmel */
      if (Math.random() < c * 0.3) tone(700 + rnd(500), 0.18, "square", 0.05, 1500 + rnd(600)); /* Stuhl quietscht */
      if (Math.random() < c * 0.2) hiss(3500, 1.5, 0.25, 0.2);               /* Papier */
      if (Math.random() < c * 0.18) tone(180, 0.16, "sine", 0.4, 60);        /* Rumms */
      if (Math.random() < c * 0.22) tone(350 + rnd(400), 0.22, "sawtooth", 0.05, 500 + rnd(500)); /* Ruf */
      if (wasp && step % 3 === 0) tone(190 + rnd(40), 0.7, "sawtooth", 0.06, 230);
      if (val.weather === 4 && Math.random() < 0.08) hiss(120, 0.7, 1.4, 0.8); /* Donner */
      var delay = 290 * (1 - 0.25 * c) * (1 + (Math.random() - 0.5) * c * 0.8);
      if (running) timers[0] = setTimeout(beat, delay);
    }
    function bell() {
      for (var i = 0; i < 10; i++) { tone(1320, 0.14, "square", 0.08, 0, i * 0.11); tone(1760, 0.14, "triangle", 0.08, 0, i * 0.11 + 0.05); }
    }
    function bubble() {
      var c = chaos();
      if (Math.random() < 0.25 + c * 0.75) {
        var text = pick(D.bubbles);
        if (wasp && Math.random() < 0.6) text = pick(D.waspBubbles);
        else if (val.weather === 5 && Math.random() < 0.5) text = D.snowBubble;
        var b = el("span", "bubble", text);
        slot = 1 - slot;
        var old = layer.querySelector(".s" + slot);
        if (old) old.remove();
        b.classList.add("s" + slot);
        b.style.left = (3 + rnd(45)) + "%"; b.style.top = (slot ? 68 : 38) + "%";
        layer.appendChild(b); setTimeout(function () { b.remove(); }, 2300);
      }
      if (c > 0.35 && Math.random() < c) {
        var f = el("span", "fly", wasp && Math.random() < 0.5 ? "🐝" : pick(["✈️", "📄", "✏️", "🧽", "🎒", "🍌"]));
        f.style.top = (10 + rnd(70)) + "%";
        layer.appendChild(f); setTimeout(function () { f.remove(); }, 2500);
      }
    }
    function stopAll() {
      running = false;
      clearTimeout(timers[0]); clearInterval(timers[1]); clearInterval(timers[2]);
      startBtn.textContent = D.start;
      clear(layer);
      meter(chaos());
    }
    function finish() {
      var avg = samples ? Math.round(sum / samples * 100) : Math.round(chaos() * 100);
      stopAll(); bell(); clock.textContent = "🔔";
      var pct = P.lang === "en" ? "%" : " %";
      var v = D.verdicts.filter(function (x) { return avg < x[0]; })[0][1];
      var c = el("div", "card");
      c.append(el("p", "count", D.done), el("p", "huge-num", avg + pct), el("p", "center", D.noise), el("p", "big", v));
      clear(out); out.appendChild(c);
      var cond = D.sliders.map(function (s) {
        var v = s[3][val[s[0]]];
        v = s[0] === "holiday" ? s[2].replace("…", v) : v;
        return s[1] + "\u00a0" + v.charAt(0).toUpperCase() + v.slice(1);
      }).join(" · ") + (wasp ? " · " + D.wasp[0] + " " + D.wasp[1] : "");
      var pct = P.lang === "en" ? "%" : " %";
      result(share, { head: D.resultTitle, lines: [{ t: avg + pct + " " + D.noise, size: 120, bold: true, color: "#c0392b" }, { t: v, size: 54, bold: true }, { t: cond, size: 36, color: "#6b6b70" }] },
        D.resultTitle + ": " + avg + pct + " " + D.noise + ". " + v);
      show(out);
    }
    var startBtn = btn(D.start, "btn primary huge", function () {
      if (running) { stopAll(); clock.textContent = "0:45"; return; }
      audioInit(); clear(out); clear(share);
      running = true; t0 = Date.now(); sum = 0; samples = 0; step = 0;
      startBtn.textContent = D.stop;
      meter(chaos()); beat(); bubble();
      timers[1] = setInterval(bubble, 900);
      timers[2] = setInterval(function () {
        var left = 45 - Math.floor((Date.now() - t0) / 1000);
        sum += chaos(); samples++;
        if (left <= 0) return finish();
        clock.textContent = "0:" + (left < 10 ? "0" : "") + left;
        meter(chaos());
      }, 500);
      scene.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    var mute = btn("🔊 " + U.soundOn, "btn ghost", function () {
      soundOn = !soundOn;
      mute.textContent = soundOn ? "🔊 " + U.soundOn : "🔇 " + U.soundOff;
      if (master) master.gain.value = soundOn ? 0.8 : 0;
    });
    var controls = el("div", "sliders");
    D.sliders.forEach(function (s) {
      var k = s[0], row = el("label", "slider"), head = el("span"), v = el("b"), inp = el("input");
      val[k] = s[4];
      inp.type = "range"; inp.min = 0; inp.max = s[3].length - 1; inp.step = 1; inp.value = s[4];
      inp.setAttribute("aria-label", s[2]);
      var set = function () { val[k] = +inp.value; v.textContent = s[3][val[k]]; meter(chaos()); };
      inp.addEventListener("input", set);
      head.append(el("span", "", s[1] + " " + s[2]), v);
      row.append(head, inp);
      controls.appendChild(row);
      v.textContent = s[3][s[4]];
    });
    var wl = el("label", "toggle"), cb = el("input");
    cb.type = "checkbox";
    cb.addEventListener("change", function () { wasp = cb.checked; meter(chaos()); });
    wl.append(cb, el("span", "", D.wasp[0] + " " + D.wasp[1]));
    controls.appendChild(wl);
    var out = el("div"), share = el("div");
    var row = el("div", "row"); row.append(startBtn, mute);
    $.append(scene, meters, row, out, share, el("p", "hint", D.tip), controls);
    meter(chaos());
    document.addEventListener("visibilitychange", function () { if (document.hidden && running) { stopAll(); clock.textContent = "0:45"; } });
  };

  E[P.type]();
})();
