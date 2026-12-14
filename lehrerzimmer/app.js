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
    var bar = el("div", "sharebar"), canvas = null;
    var draw = function () { return canvas || (canvas = card(spec)); }; /* erst beim Klick zeichnen (Lighthouse TBT) */
    var mkFile = function () {
      if (!window.File) return null;
      var bin = atob(draw().toDataURL("image/png").split(",")[1]), u = new Uint8Array(bin.length);
      for (var i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
      return new File([u], P.slug + ".png", { type: "image/png" });
    };
    var save = function () {
      var a = el("a");
      a.href = draw().toDataURL("image/png"); a.download = P.slug + ".png";
      document.body.appendChild(a); a.click(); a.remove();
    };
    bar.appendChild(btn(U.share, "btn primary", function () {
      var data = { title: document.title, text: text, url: url }, file = navigator.share && navigator.canShare ? mkFile() : null;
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
  /* ---------- Gemeinsame Bausteine v2 ---------- */
  var XS = {
    de: { cheek: "Dreistigkeit", best: "Bestwert", newBest: "Neuer Bestwert!", random: "Zufällig", streak: "Serie", mute: "Ton aus", unmute: "Ton an", times: "Mal",
      hit: ["Richtig. Überraschend.", "Genau. Du hast Erfahrung.", "Stimmt. Das Seminar wäre stolz.", "Sitzt. Ohne Handbuch."],
      half: ["Geht so. Nicht falsch, nicht gut.", "Mit Glück überlebt. Mit Plan besser.", "Teilweise. Wie jede Besprechung."],
      miss: ["Mutig. Aber nein.", "Das merkst du spätestens am Montag.", "Das wäre eine Meldung an das Sekretariat.", "Autsch. Notiz an dich selbst."],
      share: "Teilen", types: "So verteilt sich dein Lehrertyp", done: "Fertig!", of: "von" },
    en: { cheek: "Audacity", best: "Best", newBest: "New best!", random: "Random", streak: "Streak", mute: "Sound off", unmute: "Sound on", times: "times",
      hit: ["Correct. Surprising.", "Exactly. You've got experience.", "Right. The training college would be proud.", "Nailed it. No manual."],
      half: ["So-so. Not wrong, not good.", "Survived by luck. Better with a plan.", "Partly. Like every meeting."],
      miss: ["Brave. But no.", "You'll notice by Monday at the latest.", "That would be a report to the office.", "Ouch. Note to self."],
      share: "Share", types: "How your teacher type splits", done: "Done!", of: "of" }
  };
  var X = XS[P.lang] || XS.de;
  var imgUrl = function (n) { return (P.imgmap && P.imgmap[n]) || (P.assets || "../img/") + n + ".webp"; };
  var pic = function (n, cls) { var i = el("img", cls); i.src = imgUrl(n); i.alt = ""; i.decoding = "async"; i.draggable = false; return i; };
  var HERO = { oracle: "h_oracle", bingo: "h_bingo", translator: "h_translator", test: "h_test", excuse: "h_excuse", grading: "h_grading", quiz: "h_quiz", cert: "h_cert", roulette: "h_roulette" };
  var store = {
    get: function (k) { try { var v = localStorage.getItem("lz_" + k); return v === null ? null : +v; } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem("lz_" + k, String(v)); } catch (e) { /* privat */ } }
  };
  var muted = store.get("mute") === 1, ac = null;
  function snd(kind) {
    if (muted) return;
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!ac) ac = new AC();
    if (ac.state === "suspended") ac.resume();
    var t = ac.currentTime;
    var n = function (f, d, ty, v, at, g) {
      var o = ac.createOscillator(), gn = ac.createGain();
      o.type = ty; o.frequency.setValueAtTime(f, t + at);
      if (g) o.frequency.exponentialRampToValueAtTime(g, t + at + d);
      gn.gain.setValueAtTime(0.0001, t + at); gn.gain.exponentialRampToValueAtTime(v, t + at + 0.015); gn.gain.exponentialRampToValueAtTime(0.0001, t + at + d);
      o.connect(gn); gn.connect(ac.destination); o.start(t + at); o.stop(t + at + d + 0.05);
    };
    if (kind === "tap") n(520, 0.06, "triangle", 0.1, 0);
    else if (kind === "ok") { n(660, 0.12, "triangle", 0.12, 0); n(990, 0.18, "triangle", 0.1, 0.09); }
    else if (kind === "bad") n(220, 0.3, "sawtooth", 0.07, 0, 110);
    else if (kind === "win") [523, 659, 784, 1047].forEach(function (f, i) { n(f, 0.2, "triangle", 0.12, i * 0.09); });
    else if (kind === "stop") n(300, 0.1, "square", 0.05, 0, 600);
    else if (kind === "bell") for (var i = 0; i < 6; i++) n(1320, 0.12, "square", 0.06, i * 0.1);
  }
  function burst(n) {
    var box = el("div", "burst"), cols = ["#ffcc33", "#ff6b6b", "#4dd4ac", "#6c8cff", "#ffffff", "#ff9f43"];
    for (var i = 0; i < (n || 40); i++) {
      var p = el("i", "conf");
      p.style.left = rnd(100) + "%"; p.style.background = pick(cols);
      p.style.setProperty("--dx", (rnd(240) - 120) + "px"); p.style.setProperty("--r", rnd(720) + "deg");
      p.style.animationDelay = (rnd(50) / 100) + "s";
      box.appendChild(p);
    }
    document.body.appendChild(box);
    setTimeout(function () { box.remove(); }, 3000);
  }
  function typeText(node, text, done) {
    var ws = String(text).split(" "), k = 0;
    if (node._t) clearInterval(node._t);
    node.textContent = "";
    node._t = setInterval(function () {
      k++; node.textContent = ws.slice(0, k).join(" ");
      if (k >= ws.length) { clearInterval(node._t); node._t = null; if (done) done(); }
    }, 38);
  }
  function mascot(n) { var w = el("div", "mascot"); w.appendChild(pic(n)); return w; }
  function bump(node) { node.classList.remove("bump"); void node.offsetWidth; node.classList.add("bump"); }
  var muteBtn = null;
  if (P.type !== "sim") {
    muteBtn = btn(muted ? "🔇" : "🔊", "mutebtn", function () {
      muted = !muted; store.set("mute", muted ? 1 : 0);
      muteBtn.textContent = muted ? "🔇" : "🔊"; muteBtn.setAttribute("aria-label", muted ? X.unmute : X.mute); if (!muted) snd("ok");
    });
    muteBtn.setAttribute("aria-label", muted ? X.unmute : X.mute);
    var hw = document.querySelector("header .wrap");
    if (hw) { hw.insertBefore(muteBtn, hw.lastChild); } else document.body.appendChild(muteBtn);
    if (HERO[P.type]) { var hr = pic(HERO[P.type], "hero"); $.parentNode.insertBefore(hr, $); }
  }

  /* ---------- Kopierer-Orakel und Ausreden ---------- */
  E.oracle = function () {
    var out = el("p", "big card oracle"), share = el("div"), i = null, hero = document.querySelector(".hero"), cnt = el("p", "hint center"), n0 = store.get("oracle") || 0;
    var go = function (n, animate) {
      i = n; clear(share);
      var done = function () {
        if (hero) hero.classList.remove("shake");
        b.disabled = false; b.textContent = D.btn; snd("ok");
        typeText(out, D.lines[i]);
        result(share, { head: D.resultTitle, lines: [{ t: D.lines[i], size: 64, bold: true }] }, D.resultTitle + ": " + D.lines[i], baseUrl + "#r=" + i);
        share.classList.add("pop"); show(share);
      };
      if (!animate) { out.textContent = D.lines[i]; return result(share, { head: D.resultTitle, lines: [{ t: D.lines[i], size: 64, bold: true }] }, D.resultTitle + ": " + D.lines[i], baseUrl + "#r=" + i); }
      b.disabled = true; out.hidden = false; out.textContent = D.warm; out.classList.add("warm"); snd("stop");
      if (hero) hero.classList.add("shake");
      store.set("oracle", ++n0); cnt.textContent = "🖨️ " + n0 + " " + (n0 === 1 && P.lang === "en" ? "time" : X.times);
      setTimeout(function () { out.classList.remove("warm"); share.classList.remove("pop"); done(); }, 1200);
    };
    var b = btn(D.btn, "btn primary huge green", function () {
      var n; do { n = rnd(D.lines.length); } while (n === i);
      out.hidden = false; go(n, true);
    });
    out.hidden = true;
    $.append(b, out, share, cnt);
    if (n0) cnt.textContent = "🖨️ " + n0 + " " + (n0 === 1 && P.lang === "en" ? "time" : X.times);
    var h = hashNum(D.lines.length);
    if (h !== null) { out.hidden = false; go(h, false); }
  };
  E.excuse = function () {
    var out = el("p", "big card oracle"), share = el("div"), last = -1, meter = el("div", "cheek"), bar = el("i");
    var total = D.because.length * D.extra.length;
    meter.append(el("span", "", X.cheek), (function () { var w = el("div", "bar"); w.appendChild(bar); return w; })());
    meter.hidden = true;
    var go = function (n, instant) {
      last = n;
      var a = D.because[n % D.because.length], e = D.extra[Math.floor(n / D.because.length)];
      var text = D.start + a + ". " + e;
      out.hidden = false; meter.hidden = false; snd("ok");
      bar.style.width = "0%"; setTimeout(function () { bar.style.width = (45 + ((n * 37) % 56)) + "%"; }, 30);
      if (instant) out.textContent = text; else typeText(out, text);
      result(share, { head: D.resultTitle, lines: [{ t: text, size: 58, bold: true }] }, text, baseUrl + "#r=" + n);
      share.classList.remove("pop"); void share.offsetWidth; share.classList.add("pop");
    };
    out.hidden = true;
    $.append(btn(D.btn, "btn primary huge", function () {
      var n; do { n = rnd(total); } while (n === last);
      go(n); show(share);
    }), meter, out, share);
    var h = hashNum(total);
    if (h !== null) go(h, true);
  };

  /* ---------- Uebersetzer ---------- */
  E.translator = function () {
    var list = el("div", "list"), out = el("div", "card flip"), share = el("div"), cur = -1;
    out.hidden = true;
    var go = function (i) {
      cur = i;
      var s = D.pairs[i][0], m = D.pairs[i][1];
      clear(out); out.hidden = false; snd("tap");
      var mm = el("p", "big meant", m);
      out.append(el("small", "", D.said), el("p", "quote", s), el("small", "", D.meant), mm);
      mm.classList.add("reveal");
      result(share, { head: D.resultTitle, lines: [{ t: s, size: 50, color: "#6b6b70" }, { t: m, size: 62, bold: true }] }, s + " → " + m, baseUrl + "#r=" + i);
      Array.prototype.forEach.call(list.children, function (c, j) { c.classList.toggle("sel", i === j); });
    };
    D.pairs.forEach(function (p, i) { list.appendChild(btn(p[0], "opt", function () { go(i); show(share); })); });
    $.append(out, share, btn("🎲 " + X.random, "btn primary", function () { var n; do { n = rnd(D.pairs.length); } while (n === cur); go(n); show(out); }), list);
    var h = hashNum(D.pairs.length);
    if (h !== null) go(h);
  };

  /* ---------- Bingo ---------- */
  E.bingo = function () {
    var grid = el("div", "bingo"), msg = el("p", "big center"), share = el("div"), prog = el("div", "bar prog"), pi = el("i");
    prog.appendChild(pi);
    var lines = [];
    for (var r = 0; r < 5; r++) {
      lines.push([0, 1, 2, 3, 4].map(function (c) { return r * 5 + c; }));
      lines.push([0, 1, 2, 3, 4].map(function (c) { return c * 5 + r; }));
    }
    lines.push([0, 6, 12, 18, 24], [4, 8, 12, 16, 20]);
    var cells, marked, wonBefore = false;
    var update = function () {
      var win = lines.filter(function (l) { return l.every(function (i) { return marked[i]; }); });
      var won = win.length > 0;
      msg.textContent = won ? D.won : "";
      if (won && !wonBefore) { burst(50); snd("win"); grid.classList.add("celebrate"); setTimeout(function () { grid.classList.remove("celebrate"); }, 900); }
      wonBefore = won;
      Array.prototype.forEach.call(grid.children, function (c, i) { c.classList.toggle("win", win.some(function (l) { return l.indexOf(i) >= 0; })); });
      var n = marked.filter(Boolean).length;
      pi.style.width = Math.round(n / 25 * 100) + "%";
      clear(share);
      share.appendChild(shareBar({ head: D.resultTitle + (won ? ": " + D.won : ""), grid: { cells: cells, marked: marked.slice() } },
        D.resultTitle + (won ? ": " + D.won : " (" + n + "/25)")));
    };
    var deal = function () {
      var pool = D.cells.slice();
      for (var i = pool.length - 1; i > 0; i--) { var j = rnd(i + 1), t = pool[i]; pool[i] = pool[j]; pool[j] = t; }
      cells = pool.slice(0, 24); cells.splice(12, 0, D.free);
      marked = cells.map(function (_, i) { return i === 12; }); wonBefore = false;
      clear(grid);
      cells.forEach(function (t, i) {
        var b = btn(t, "cell" + (i === 12 ? " on" : ""), function () {
          if (i === 12) return;
          marked[i] = !marked[i];
          b.classList.toggle("on", marked[i]);
          b.setAttribute("aria-pressed", marked[i]);
          if (marked[i]) { snd("tap"); bump(b); }
          update();
        });
        b.style.animationDelay = (i * 18) + "ms";
        b.setAttribute("aria-pressed", i === 12);
        grid.appendChild(b);
      });
      update();
    };
    $.append(prog, grid, msg, share, btn(D.btn, "btn ghost", deal));
    deal();
  };

  /* ---------- Lehrertyp-Test ---------- */
  E.test = function () {
    var box = el("div"), share = el("div"), prog = el("div", "bar prog"), pi = el("i");
    prog.appendChild(pi); prog.hidden = true;
    var finish = function (t, score) {
      clear(box); prog.hidden = true; snd("win"); burst(30);
      var ty = D.types[t];
      var c = el("div", "card result pop");
      c.append(mascot("t1"), el("p", "big", ty[0]), el("p", "", ty[1]));
      if (score) {
        var tot = score.reduce(function (a, b) { return a + b; }, 0) || 1;
        c.appendChild(el("small", "", X.types));
        D.types.forEach(function (x, k) {
          var row = el("div", "meter"), bar = el("div", "bar"), bi = el("i");
          bi.style.width = "0%"; bar.appendChild(bi); row.append(el("span", "", x[0]), bar); c.appendChild(row);
          setTimeout(function () { bi.style.width = Math.round(score[k] / tot * 100) + "%"; }, 120 + k * 120);
        });
      }
      box.appendChild(c);
      result(share, { head: D.resultTitle, lines: [{ t: ty[0], size: 76, bold: true, color: "#2f5d50" }, { t: ty[1], size: 48 }] },
        D.resultTitle + ": " + ty[0], baseUrl + "#r=" + t, U.again, start);
      show(box);
    };
    var ask = function (i, score) {
      clear(box); clear(share); prog.hidden = false; pi.style.width = Math.round(i / D.questions.length * 100) + "%";
      var q = D.questions[i], w = el("div", "slide");
      w.append(el("p", "count", (i + 1) + " / " + D.questions.length), el("h2", "", q[0]));
      q[1].forEach(function (a, k) {
        w.appendChild(btn(a, "opt", function () {
          snd("tap"); score[k]++;
          if (i + 1 < D.questions.length) return ask(i + 1, score);
          var max = Math.max.apply(null, score), best = [];
          score.forEach(function (v, n) { if (v === max) best.push(n); });
          finish(best.indexOf(k) >= 0 ? k : best[0], score);
        }));
      });
      box.appendChild(w);
    };
    var start = function () { history.replaceState(null, "", baseUrl); ask(0, [0, 0, 0, 0]); };
    $.append(prog, box, share);
    var h = hashNum(D.types.length);
    if (h !== null) finish(h); else box.appendChild(btn(D.start, "btn primary huge", start));
  };

  /* ---------- Korrektur-Tacho ---------- */
  E.grading = function () {
    var stats = el("div", "stats"), t = el("div"), n = el("div"), area = el("div"), share = el("div"), tb = el("div", "bar prog timebar"), ti = el("i");
    tb.appendChild(ti); stats.append(t, n);
    var bestEl = el("p", "hint center"), best = store.get("grading");
    var paintBest = function () { bestEl.textContent = "🏁 " + X.best + ": " + (best === null ? "–" : best); };
    var count = 0, end = 0, timer = null, nextInt = 0, blocked = false;
    var paint = function (left) { t.textContent = D.time + ": " + left + " s"; n.textContent = D.count + ": " + count; ti.style.width = Math.max(0, left / 20 * 100) + "%"; };
    var finish = function () {
      clearInterval(timer); clear(area); snd("bell");
      var v = D.verdicts.filter(function (x) { return count < x[0]; })[0][1];
      var isBest = best === null || count > best;
      if (isBest) { best = count; store.set("grading", count); burst(40); }
      paintBest();
      var c = el("div", "card result pop");
      c.append(mascot(count < 25 ? "t1" : count < 55 ? "t2" : "t3"), el("p", "huge-num", String(count)), el("p", "center", D.unit), el("p", "big", v));
      if (isBest) c.appendChild(el("p", "badge", "🏆 " + X.newBest));
      area.appendChild(c);
      result(share, { head: D.resultTitle, lines: [{ t: String(count), size: 220, bold: true, color: "#c0392b" }, { t: D.unit, size: 48 }, { t: v, size: 48, bold: true }] },
        D.resultTitle + ": " + count + " " + D.unit, null, U.again, start);
      paint(0); show(area);
    };
    var plus = function (ev, tap) {
      var r = tap.getBoundingClientRect(), p = el("span", "plus", "+1"), a = tap.parentNode;
      p.style.left = Math.max(10, Math.min(r.width - 30, (ev.clientX || r.left + r.width / 2) - r.left)) + "px"; p.style.top = "-14px";
      a.appendChild(p); setTimeout(function () { p.remove(); }, 700);
    };
    var start = function () {
      clear(area); clear(share);
      count = 0; blocked = false; end = Date.now() + 20000; nextInt = 8 + rnd(6);
      var tap = btn(D.tap, "btn primary huge tap", function (ev) {
        if (blocked || Date.now() >= end) return;
        count++; snd("tap"); bump(n); plus(ev, tap); paint(Math.ceil((end - Date.now()) / 1000));
        if (count >= nextInt) {
          blocked = true; nextInt += 10 + rnd(10); snd("bad");
          var it = pick(D.interrupts), box = el("div", "interrupt pop");
          box.append(el("p", "big", it[0]), btn(it[1], "btn", function () { blocked = false; box.remove(); tap.hidden = false; snd("ok"); }));
          tap.hidden = true; area.appendChild(box);
        }
      });
      var holder = el("div", "tapzone"); holder.appendChild(tap);
      area.appendChild(holder); paint(20);
      clearInterval(timer);
      timer = setInterval(function () {
        var left = Math.ceil((end - Date.now()) / 1000);
        if (left <= 0) finish(); else paint(left);
      }, 200);
    };
    paint(20); paintBest();
    area.appendChild(btn(D.start, "btn primary huge", start));
    $.append(stats, tb, area, share, bestEl);
  };

  /* ---------- Pausenaufsicht ---------- */
  E.quiz = function () {
    var box = el("div"), share = el("div"), prog = el("div", "bar prog"), pi = el("i"), best = store.get("quiz"), streak = 0;
    prog.appendChild(pi); prog.hidden = true;
    var bestEl = el("p", "hint center"), paintBest = function () { bestEl.textContent = "🏁 " + X.best + ": " + (best === null ? "–" : best + " / " + D.questions.length * 2); };
    var finish = function (score) {
      clear(box); prog.hidden = true;
      var max = D.questions.length * 2;
      var v = D.verdicts.filter(function (x) { return score < x[0]; })[0][1];
      var isBest = best === null || score > best;
      if (isBest) { best = score; store.set("quiz", score); }
      if (score >= max * 0.7 || isBest) { burst(40); snd("win"); } else snd("bell");
      paintBest();
      var c = el("div", "card result pop");
      c.append(mascot(score >= max * 0.7 ? "t1" : score >= max * 0.4 ? "t2" : "t3"), el("p", "huge-num", score + " / " + max), el("p", "center", D.score), el("p", "big", v));
      if (isBest) c.appendChild(el("p", "badge", "🏆 " + X.newBest));
      box.appendChild(c);
      result(share, { head: D.resultTitle, lines: [{ t: score + " / " + max, size: 170, bold: true, color: "#2f5d50" }, { t: D.score, size: 48 }, { t: v, size: 52, bold: true }] },
        D.resultTitle + ": " + score + "/" + max + " " + D.score, null, U.again, function () { streak = 0; ask(0, 0); });
      show(box);
    };
    var ask = function (i, score) {
      clear(box); clear(share); prog.hidden = false; pi.style.width = Math.round(i / D.questions.length * 100) + "%";
      var q = D.questions[i];
      var opts = q[1].slice().sort(function () { return Math.random() - 0.5; });
      var fb = el("div"), w = el("div", "slide");
      w.append(el("p", "count", (i + 1) + " / " + D.questions.length + (streak > 1 ? " · 🔥 " + X.streak + " " + streak : "")), el("h2", "", q[0]));
      var bs = opts.map(function (o) {
        var b = btn(o[0], "opt", function () {
          bs.forEach(function (x, j) { x.disabled = true; if (opts[j][1] === 2) x.classList.add("right"); });
          if (o[1] === 0) b.classList.add("wrong"); else if (o[1] === 1) b.classList.add("half");
          if (o[1] === 2) { streak++; snd("ok"); b.classList.add("jump"); } else { streak = 0; snd("bad"); box.classList.add("shake"); setTimeout(function () { box.classList.remove("shake"); }, 400); }
          var reply = o[1] === 2 ? pick(X.hit) : o[1] === 1 ? pick(X.half) : pick(X.miss);
          var card = el("p", "card pop"); card.append(el("b", "", "+" + o[1] + " · " + reply), document.createElement("br"), el("span", "", q[2]));
          fb.append(card, btn(D.next, "btn primary", function () { snd("tap"); if (i + 1 < D.questions.length) ask(i + 1, score + o[1]); else finish(score + o[1]); }));
          show(fb);
        });
        w.appendChild(b);
        return b;
      });
      w.appendChild(fb); box.appendChild(w);
    };
    $.append(prog, box, share, bestEl);
    paintBest();
    box.appendChild(btn(D.start, "btn primary huge", function () { streak = 0; ask(0, 0); }));
  };

  /* ---------- Urkunde ---------- */
  E.cert = function () {
    var name = el("input"), list = el("div", "list"), out = el("div", "card cert"), share = el("div"), sel = 0;
    name.type = "text"; name.maxLength = 30; name.placeholder = D.namePh; name.id = "n";
    D.awards.forEach(function (a, i) {
      var o = btn(a, "opt" + (i === 0 ? " sel" : ""), function () {
        sel = i; snd("tap");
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
      clear(out); out.hidden = false; out.classList.remove("stamp"); void out.offsetWidth; out.classList.add("stamp");
      out.append(el("p", "cert-head", "🏆 " + D.head), el("p", "", D["for"]), el("p", "big", who), el("p", "", D.reason), el("p", "big", what), el("small", "", D.sign));
      snd("win"); burst(50);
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
      b.disabled = false; burst(24); snd("win");
      result(share, { head: D.resultTitle, lines: parts.map(function (p) { return { t: p, size: 48, bold: true }; }) },
        D.resultTitle + " – " + parts.join(", "), baseUrl + "#h=" + n);
    };
    var b = btn(D.btn, "btn primary huge", function () {
      b.disabled = true; clear(share);
      var steps = 0;
      vals.forEach(function (v) { v.parentNode.classList.add("spin"); v.parentNode.classList.remove("landed"); });
      var tick = setInterval(function () {
        D.reels.forEach(function (r, i) {
          if (steps < 8 + i * 4) { cur[i] = rnd(r.length); vals[i].textContent = r[cur[i]]; }
          else if (vals[i].parentNode.classList.contains("spin")) { vals[i].parentNode.classList.remove("spin"); vals[i].parentNode.classList.add("landed"); snd("stop"); }
        });
        if (++steps >= 8 + 4 * 4 + 1) { clearInterval(tick); finish(); show(share); }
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

  /* ---------- Klassenzimmer-Simulator (v2) ---------- */
  E.sim = function () {
    var Q1 = P.lang === "en" ? "\u201c" : "\u201e", Q2 = P.lang === "en" ? "\u201d" : "\u201c";
    var val = {}, wasp = false, running = false, ctx = null, master = null, soundOn = true;
    var timers = [], t0 = 0, sum = 0, samples = 0, step = 0, calm = 0, spike = 0, used = 0, lastAct = 0, peak = 0;
    var A = P.assets || "../img/";
    var img = function (n, cls) { var i = el("img", cls); i.src = (P.imgmap && P.imgmap[n]) || A + n + ".webp"; i.alt = ""; i.decoding = "async"; i.draggable = false; return i; };
    var scene = el("div", "scene2"), layer = el("div", "layer");
    var bg = img("bg", "s-bg"), tw = el("div", "s-teacher"), kw = el("div", "s-kids");
    var t1 = img("t1"), t2 = img("t2"), t3 = img("t3"), k1 = img("k1"), k2 = img("k2");
    tw.append(t1, t2, t3); kw.append(k1, k2);
    var vign = el("div", "s-vign"), clock = el("div", "s-clock", "0:45"), mood = el("div", "s-mood", "🙂");
    var combo = el("div", "s-combo");
    scene.append(bg, vign, tw, kw, layer, clock, mood, combo);
    var inner = el("p", "inner"), innerL = el("small", "", U.brand);
    var meters = el("div", "meters"), bars = {};
    [["lesson", D.lesson], ["noise", D.noise], ["nerves", D.nerves]].forEach(function (m) {
      var row = el("div", "meter"), i = el("i"), bar = el("div", "bar");
      bar.appendChild(i); row.append(el("span", "", m[1]), bar);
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
      return Math.max(0, Math.min(1, c - calm + spike));
    };
    /* immer genau EIN Bild je Figur, voll deckend - nie ueberblenden (Nutzer 14.12. 21:07) */
    var op = function (n, on) {
      var d = on ? "block" : "none";
      if (n.style.display && n.style.display !== d) [].forEach.call(layer.querySelectorAll(".bubble"), function (x) { x.remove(); }); /* Sprecher wechselt -> Blase weg */
      n.style.display = d;
    };
    var meter = function (c) {
      c = c === undefined ? chaos() : c;
      bars.lesson.style.width = Math.round((1 - c) * 100) + "%";
      bars.noise.style.width = Math.round(8 + c * 92) + "%";
      bars.nerves.style.width = Math.round(Math.max(0.04, Math.min(1, 1 - c * 0.85 + val.coffee / 40)) * 100) + "%";
      mood.textContent = c < 0.2 ? "🙂" : c < 0.4 ? "😐" : c < 0.6 ? "😅" : c < 0.8 ? "😵‍💫" : "🫠";
      /* Figuren: harter Bildwechsel */
      op(t1, c < 0.4); op(t2, c >= 0.4 && c < 0.7); op(t3, c >= 0.7);
      op(k1, c < 0.4); op(k2, c >= 0.4);
      scene.style.setProperty("--c", c.toFixed(2));
      scene.style.setProperty("--amp", (running ? 1 + c * 14 : 0) + "px");
      scene.style.setProperty("--spd", (1.5 - c * 1.1).toFixed(2) + "s");
      scene.classList.toggle("run", running);
      scene.classList.toggle("quake", running && c > 0.8);
    };
    /* --- Ton (WebAudio, alles erzeugt) --- */
    var noiseBuf;
    function audioInit() {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!ctx) {
        ctx = new AC(); master = ctx.createGain(); master.connect(ctx.destination);
        noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
        var d = noiseBuf.getChannelData(0);
        for (var i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      }
      ctx.resume(); master.gain.value = soundOn ? 0.8 : 0;
    }
    function tone(f, dur, type, vol, glide, delay) {
      if (!ctx) return;
      var t = ctx.currentTime + (delay || 0), o = ctx.createOscillator(), g = ctx.createGain();
      o.type = type; o.frequency.setValueAtTime(f, t);
      if (glide) o.frequency.exponentialRampToValueAtTime(glide, t + dur);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g); g.connect(master); o.start(t); o.stop(t + dur + 0.05);
    }
    function hiss(freq, q, dur, vol) {
      if (!ctx) return;
      var t = ctx.currentTime, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      s.buffer = noiseBuf; f.type = "bandpass"; f.frequency.value = freq; f.Q.value = q;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + dur * 0.3); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      s.connect(f); f.connect(g); g.connect(master); s.start(t, Math.random() * 0.5, dur);
    }
    var TUNE = [0, 4, 7, 4, 9, 7, 4, null, 5, 9, 12, 9, 7, 4, 2, null, 0, 4, 7, 12, 11, 7, 9, null, 5, 4, 2, 7, 0, null, null, null];
    function beat() {
      var c = chaos(), n = TUNE[step % TUNE.length];
      step++;
      if (n !== null && Math.random() > c * 0.25) {
        var detune = (Math.random() - 0.5) * c * c * 3.5;
        tone(261.63 * Math.pow(2, (n + detune) / 12), 0.34, c > 0.6 ? "sawtooth" : "triangle", c > 0.6 ? 0.07 : 0.16);
      }
      hiss(500 + rnd(500), 0.8, 0.5, 0.02 + c * 0.22);
      if (Math.random() < c * 0.3) tone(700 + rnd(500), 0.18, "square", 0.05, 1500 + rnd(600));
      if (Math.random() < c * 0.2) hiss(3500, 1.5, 0.25, 0.2);
      if (Math.random() < c * 0.18) tone(180, 0.16, "sine", 0.4, 60);
      if (Math.random() < c * 0.22) tone(350 + rnd(400), 0.22, "sawtooth", 0.05, 500 + rnd(500));
      if (wasp && step % 3 === 0) tone(190 + rnd(40), 0.7, "sawtooth", 0.06, 230);
      if (val.weather === 4 && Math.random() < 0.08) hiss(120, 0.7, 1.4, 0.8);
      var delay = 290 * (1 - 0.25 * c) * (1 + (Math.random() - 0.5) * c * 0.8);
      if (running) timers[0] = setTimeout(beat, delay);
    }
    function bell() { for (var i = 0; i < 10; i++) { tone(1320, 0.14, "square", 0.08, 0, i * 0.11); tone(1760, 0.14, "triangle", 0.08, 0, i * 0.11 + 0.05); } }
    function ding() { tone(880, 0.12, "triangle", 0.12); tone(1320, 0.2, "triangle", 0.1, 0, 0.08); }
    /* --- Szene --- */
    /* Sprecher-Ankerpunkte (Kopf) als Anteil der Figurenbilder: [x, y] */
    var HEADS = { k1: [[0.13, 0.03], [0.375, 0.03], [0.625, 0.03], [0.87, 0.03]], k2: [[0.09, 0.33], [0.41, 0.06], [0.595, 0.34]] };
    var lastKid = -1;
    function say(text, who) {
      var dup = false; [].forEach.call(layer.querySelectorAll(".bubble"), function (x) { if (x.textContent === text) dup = true; }); if (dup) return;
      var fig, pt;
      if (who === 0) {
        fig = [t1, t2, t3].filter(function (i) { return i.style.display !== "none"; })[0]; pt = [0.5, 0.04]; who = "teacher";
      } else {
        fig = k1.style.display !== "none" ? k1 : k2;
        var hs = HEADS[fig === k1 ? "k1" : "k2"], j = rnd(hs.length);
        if (j === lastKid) j = (j + 1) % hs.length;
        lastKid = j; pt = hs[j]; who = "kid" + j;
      }
      var b = el("span", "bubble", text), tail = el("i", "tail");
      b.appendChild(tail); b.setAttribute("data-who", who); b.setAttribute("data-fx", pt[0]); b.setAttribute("data-fy", pt[1]);
      layer.appendChild(b);
      /* offset-Masse sind unabhaengig von der Pop-Animation */
      var sr = scene.getBoundingClientRect(), fr = fig.getBoundingClientRect();
      var px = fr.left - sr.left + pt[0] * fr.width, py = fr.top - sr.top + pt[1] * fr.height;
      if (fig === k2 && (who === "kid0" || who === "kid2")) b.style.maxWidth = "29%"; /* schmal, sonst vor dem Gesicht in der Mitte */
      var W = scene.clientWidth, bw = b.offsetWidth, bh = b.offsetHeight;
      var tf = [t1, t2, t3].filter(function (i) { return i.style.display !== "none"; })[0];
      var minX = who === "teacher" ? 5 : Math.max(5, tf.getBoundingClientRect().right - sr.left - 4);
      var k = fig === k2 ? (who === "kid0" ? bw - 16 : who === "kid2" ? 16 : bw / 2) : bw / 2; /* nicht vor Nachbargesichter */
      var x = Math.max(minX, Math.min(W - bw - 5, px - k)), y = Math.max(4, py - bh - 11);
      b.style.left = x + "px"; b.style.top = y + "px";
      tail.style.left = Math.max(12, Math.min(bw - 12, px - x)) + "px";
      b.style.transformOrigin = (px - x) + "px 100%";
      [].forEach.call(layer.querySelectorAll(".bubble"), function (o) {
        if (o === b) return;
        if (o.getAttribute("data-who") === who || (o.offsetLeft < x + bw && o.offsetLeft + o.offsetWidth > x && o.offsetTop < y + bh + 10 && o.offsetTop + o.offsetHeight + 10 > y)) o.remove();
      });
      setTimeout(function () { b.remove(); }, 2400);
    }
    function think(c) {
      var set = c < 0.35 ? D.inner.low : c < 0.7 ? D.inner.mid : D.inner.high;
      inner.textContent = Q1 + pick(set) + Q2;
      inner.classList.remove("swap"); void inner.offsetWidth; inner.classList.add("swap");
    }
    function bubble() {
      var c = chaos();
      if (Math.random() < 0.25 + c * 0.75) {
        var text = pick(D.bubbles);
        if (wasp && Math.random() < 0.6) text = pick(D.waspBubbles);
        else if (val.weather === 5 && Math.random() < 0.5) text = D.snowBubble;
        say(text);
      }
      if (c > 0.3 && Math.random() < c) {
        var f = el("span", "fly", wasp && Math.random() < 0.5 ? "🐝" : pick(["✈️", "📄", "✏️", "🧽", "🎒", "🍌"]));
        f.style.top = (12 + rnd(55)) + "%";
        layer.appendChild(f); setTimeout(function () { f.remove(); }, 2500);
      }
    }
    function confetti(box, n) {
      var cols = ["#ffcc33", "#ff6b6b", "#4dd4ac", "#6c8cff", "#fff"];
      for (var i = 0; i < n; i++) {
        var p = el("i", "conf");
        p.style.left = rnd(100) + "%"; p.style.background = pick(cols);
        p.style.setProperty("--dx", (rnd(160) - 80) + "px"); p.style.setProperty("--r", rnd(720) + "deg");
        p.style.animationDelay = (rnd(40) / 100) + "s";
        box.appendChild(p);
      }
      setTimeout(function () { clear(box); }, 2600);
    }
    function stopAll() {
      running = false;
      clearTimeout(timers[0]); clearInterval(timers[1]); clearInterval(timers[2]);
      startBtn.textContent = D.start; startBtn.classList.remove("stop");
      clear(layer); calm = 0; spike = 0; meter();
      Array.prototype.forEach.call(acts.children, function (b) { b.disabled = true; });
    }
    var best = null;
    try { best = localStorage.getItem("lz_sim_best_" + P.lang); best = best === null ? null : +best; } catch (e) { best = null; }
    var bestEl = el("p", "hint best");
    var paintBest = function () { bestEl.textContent = D.best + ": " + (best === null ? D.none : best + (P.lang === "en" ? "%" : " %")); };
    function finish() {
      var avg = samples ? Math.round(sum / samples * 100) : Math.round(chaos() * 100);
      stopAll(); bell(); clock.textContent = "🔔";
      var pct = P.lang === "en" ? "%" : " %";
      var v = D.verdicts.filter(function (x) { return avg < x[0]; })[0][1];
      var isBest = best !== null && avg < best;
      if (best === null || avg < best) { best = avg; try { localStorage.setItem("lz_sim_best_" + P.lang, String(avg)); } catch (e) { /* privat */ } }
      paintBest();
      var c = el("div", "card result pop"), cf = el("div", "confbox");
      c.append(cf, el("p", "count", D.done), el("p", "huge-num", avg + pct), el("p", "center", D.noise), el("p", "big", v));
      if (isBest) c.appendChild(el("p", "badge", "🏆 " + D.newBest));
      c.appendChild(el("p", "hint center", D.actAll + ": " + used));
      clear(out); out.appendChild(c);
      if (avg < 50 || isBest) confetti(cf, 36);
      var cond = D.sliders.map(function (s) {
        var x = s[3][val[s[0]]];
        x = s[0] === "holiday" ? s[2].replace("…", x) : x;
        return s[1] + "\u00a0" + x.charAt(0).toUpperCase() + x.slice(1);
      }).join(" · ") + (wasp ? " · " + D.wasp[0] + " " + D.wasp[1] : "");
      result(share, { head: D.resultTitle, lines: [{ t: avg + pct + " " + D.noise, size: 120, bold: true, color: "#c0392b" }, { t: v, size: 54, bold: true }, { t: cond, size: 36, color: "#6b6b70" }] },
        D.resultTitle + ": " + avg + pct + " " + D.noise + ". " + v);
      show(out);
    }
    var startBtn = btn(D.start, "btn primary huge go", function () {
      if (running) { stopAll(); clock.textContent = "0:45"; return; }
      audioInit(); clear(out); clear(share);
      running = true; t0 = Date.now(); sum = 0; samples = 0; step = 0; calm = 0; spike = 0; used = 0; lastAct = 0;
      startBtn.textContent = D.stop; startBtn.classList.add("stop");
      Array.prototype.forEach.call(acts.children, function (b) { b.disabled = false; });
      meter(); beat(); bubble(); think(chaos());
      timers[1] = setInterval(bubble, 900);
      timers[2] = setInterval(function () {
        var left = 45 - Math.floor((Date.now() - t0) / 1000);
        calm = Math.max(0, calm - 0.012); spike = Math.max(0, spike - 0.012);
        sum += chaos(); samples++;
        if (samples % 8 === 0) think(chaos());
        if (left <= 0) return finish();
        clock.textContent = "0:" + (left < 10 ? "0" : "") + left;
        meter();
      }, 500);
      scene.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    var mute = btn("🔊 " + U.soundOn, "btn ghost", function () {
      soundOn = !soundOn;
      mute.textContent = soundOn ? "🔊 " + U.soundOn : "🔇 " + U.soundOff;
      if (master) master.gain.value = soundOn ? 0.8 : 0;
    });
    /* Eingriffe */
    var acts = el("div", "acts");
    D.acts.forEach(function (a) {
      var b = btn("", "act", function () {
        if (!running) return;
        var now = Date.now();
        if (now - lastAct < 2500) { toast(D.actWait); return; }
        lastAct = now; used++; calm += a[3]; ding();
        say(a[2], 0); meter();
        b.classList.remove("hit"); void b.offsetWidth; b.classList.add("hit");
      });
      b.disabled = true;
      b.append(el("span", "ai", a[0]), el("span", "al", a[1]));
      acts.appendChild(b);
    });
    /* Antippen der Szene: Klasse provozieren / seufzen */
    scene.addEventListener("pointerdown", function (ev) {
      if (!running) return;
      var r = scene.getBoundingClientRect();
      if ((ev.clientY - r.top) / r.height > 0.5) {
        spike = Math.min(0.3, spike + 0.06); say(pick(D.bubbles));
        var f = el("span", "fly", pick(["📄", "✈️", "✏️"])); f.style.top = (30 + rnd(40)) + "%";
        layer.appendChild(f); setTimeout(function () { f.remove(); }, 2500);
      } else say(pick(D.sigh), 0);
      scene.classList.remove("tap"); void scene.offsetWidth; scene.classList.add("tap");
      meter();
    });
    var controls = el("div", "sliders");
    D.sliders.forEach(function (s) {
      var k = s[0], row = el("label", "slider"), head = el("span"), v = el("b"), inp = el("input");
      val[k] = s[4];
      inp.type = "range"; inp.min = 0; inp.max = s[3].length - 1; inp.step = 1; inp.value = s[4];
      inp.setAttribute("aria-label", s[2]);
      inp.addEventListener("input", function () { val[k] = +inp.value; v.textContent = s[3][val[k]]; meter(); });
      head.append(el("span", "", s[1] + " " + s[2]), v);
      row.append(head, inp); controls.appendChild(row);
      v.textContent = s[3][s[4]];
    });
    var wl = el("label", "toggle"), cb = el("input");
    cb.type = "checkbox";
    cb.addEventListener("change", function () { wasp = cb.checked; meter(); });
    wl.append(cb, el("span", "", D.wasp[0] + " " + D.wasp[1]));
    controls.appendChild(wl);
    var out = el("div"), share = el("div");
    var row = el("div", "row"); row.append(startBtn, mute);
    inner.textContent = Q1 + D.inner.low[0] + Q2;
    var innerBox = el("div", "innerbox"); innerBox.append(innerL, inner);
    innerL.textContent = D.inner_l;
    paintBest();
    $.append(scene, innerBox, meters, row, el("p", "acth", D.actHead), acts, out, share, bestEl, el("p", "hint", D.tapHint), el("p", "hint", D.tip), controls);
    meter();
    document.addEventListener("visibilitychange", function () { if (document.hidden && running) { stopAll(); clock.textContent = "0:45"; } });
  };

  E[P.type]();
})();
