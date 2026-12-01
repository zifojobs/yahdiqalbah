/* Lecteur de verset — Institut Yahdi Qalbah (pilote privé).
   Les données (arabe, traduction, minutage mot à mot) viennent de data/NNN.json, fabriqués par _build_lecture.py depuis quran.com.
   Aucun arabe n'est écrit dans ce fichier. */
(function () {
  "use strict";
  var $ = function (s) { return document.querySelector(s); };
  var aud = $("#aud"), elVersets = $("#versets"), elMsg = $("#msg"), elSel = $("#sel"), elTitre = $("#titre");
  var btnJouer = $("#jouer"), elTour = $("#tour"), elTourBarre = $("#tour-barre");

  var S = null;            // sourate chargée
  var V = [];              // versets
  var W = [];              // W[v][i] = élément du mot
  var SEG = [];            // segments {t0,t1,v,i} triés par temps
  var rate = 1, mode = "continu", unite = "normal";   // unite : "normal" | "mot"
  var stopAt = null, vLogic = 0, pauseTimer = null, attente = false;
  var cur = { seg: -1, v: -1 }, reduit = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var pref = {};
  try { pref = JSON.parse(localStorage.getItem("yq-lecture") || "{}"); } catch (e) { pref = {}; }
  function sauve() { try { localStorage.setItem("yq-lecture", JSON.stringify({ n: S && S.n, rate: rate, mode: mode, fr: !document.body.classList.contains("sans-fr") })); } catch (e) {} }

  aud.preservesPitch = true; aud.mozPreservesPitch = true; aud.webkitPreservesPitch = true;

  function msg(t) { elMsg.textContent = t || ""; }
  function fetchJson(u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error(u + " : " + r.status); return r.json(); }); }

  /* ---------- chargement d'une sourate ---------- */
  function charge(n) {
    stopAll();
    msg("Chargement…");
    return fetchJson("data/" + ("00" + n).slice(-3) + ".json").then(function (d) {
      S = d; V = d.versets; W = []; SEG = []; cur = { seg: -1, v: -1 };
      elTitre.innerHTML = "";
      elTitre.appendChild(document.createTextNode(d.n + ". " + d.nom + " — " + d.fr));
      var ar = document.createElement("span"); ar.className = "ar"; ar.lang = "ar"; ar.textContent = d.ar; elTitre.appendChild(ar);
      elVersets.innerHTML = "";
      V.forEach(function (v, vi) {
        var art = document.createElement("article"); art.className = "verset"; art.id = "v" + v.n;
        var tete = document.createElement("div"); tete.className = "entete";
        var num = document.createElement("button"); num.className = "num"; num.type = "button"; num.dataset.v = vi;
        num.textContent = v.n; num.setAttribute("aria-label", "Écouter le verset " + v.n);
        tete.appendChild(num); art.appendChild(tete);
        var p = document.createElement("p"); p.className = "ar"; p.lang = "ar"; p.dir = "rtl";
        W[vi] = [];
        v.mots.forEach(function (m, i) {
          var s = document.createElement("span"); s.className = "mot"; s.dataset.v = vi; s.dataset.i = i; s.textContent = m;
          W[vi][i] = s; p.appendChild(s); if (i < v.mots.length - 1) p.appendChild(document.createTextNode(" "));
        });
        art.appendChild(p);
        if (v.fr) { var f = document.createElement("p"); f.className = "fr"; f.textContent = v.fr; art.appendChild(f); }
        elVersets.appendChild(art);
        v.seg.forEach(function (x) { SEG.push({ t0: x[1], t1: x[2], v: vi, i: x[0] }); });
      });
      SEG.sort(function (a, b) { return a.t0 - b.t0 || a.t1 - b.t1; });
      aud.src = d.audio; aud.load();
      elSel.value = String(n); sauve();
      msg(""); window.scrollTo(0, 0);
    }).catch(function (e) { msg("Impossible de charger cette sourate. Vérifie ta connexion. (" + e.message + ")"); });
  }

  /* ---------- lecture ---------- */
  function pret(cb) { if (aud.readyState >= 1) cb(); else aud.addEventListener("loadedmetadata", function f() { aud.removeEventListener("loadedmetadata", f); cb(); }); }
  function lance(t0, fin, u) {
    clearPause(); unite = u || "normal"; stopAt = fin;
    pret(function () {
      aud.currentTime = Math.max(0, t0); aud.playbackRate = rate;
      var p = aud.play(); if (p && p.catch) p.catch(function () { msg("Appuie sur lecture pour démarrer le son."); });
    });
  }
  function start(vi) {                      // lance selon le mode, depuis le verset vi
    if (!V.length) return;
    vi = Math.max(0, Math.min(V.length - 1, vi)); vLogic = vi;
    lance(V[vi].t0, mode === "continu" ? null : V[vi].t1, "normal");
  }
  function playMot(vi, i) {
    var s = null;
    for (var k = 0; k < SEG.length; k++) if (SEG[k].v === vi && SEG[k].i === i) { s = SEG[k]; break; }
    if (!s) { msg("Ce mot n’a pas de minutage : écoute le verset en entier."); return; }
    msg(""); vLogic = vi; lance(s.t0 - 0.03, s.t1 + 0.06, "mot");
  }
  function clearPause() { if (pauseTimer) { clearTimeout(pauseTimer); pauseTimer = null; } attente = false; elTour.classList.remove("on"); }
  function stopAll() { clearPause(); try { aud.pause(); } catch (e) {} stopAt = null; unite = "normal"; majBouton(); }

  function atteintFin() {                    // appelé quand le temps dépasse stopAt
    if (unite === "mot") { aud.pause(); stopAt = null; majBouton(); return; }
    if (mode === "boucle") { aud.currentTime = V[vLogic].t0; stopAt = V[vLogic].t1; return; }
    if (mode === "repetez") {
      aud.pause(); stopAt = null;
      var ms = ((V[vLogic].t1 - V[vLogic].t0) / rate) * 1000 + 800;
      attente = true; elTour.classList.add("on");
      elTourBarre.style.transition = "none"; elTourBarre.style.width = "0"; void elTourBarre.offsetWidth;
      elTourBarre.style.transition = "width " + ms + "ms linear"; elTourBarre.style.width = "100%";
      majBouton();
      pauseTimer = setTimeout(function () { clearPause(); if (vLogic + 1 < V.length) start(vLogic + 1); else stopAll(); }, ms);
      return;
    }
    aud.pause(); stopAt = null; majBouton();
  }

  /* ---------- suivi du mot courant ---------- */
  function segAt(t) {                        // dernier segment commencé avant t
    var lo = 0, hi = SEG.length - 1, r = -1;
    while (lo <= hi) { var m = (lo + hi) >> 1; if (SEG[m].t0 <= t) { r = m; lo = m + 1; } else hi = m - 1; }
    return r;
  }
  function verseAt(t) { for (var k = 0; k < V.length; k++) if (t >= V[k].t0 && t < V[k].t1 + 0.05) return k; return -1; }
  function maj() {
    if (V.length) {
      var t = aud.currentTime, k = segAt(t), s = k >= 0 ? SEG[k] : null;
      if (s && t > s.t1 + 0.4) { k = -1; s = null; }
      if (k !== cur.seg) {
        var o = SEG[cur.seg]; if (o && W[o.v] && W[o.v][o.i]) W[o.v][o.i].classList.remove("cur");
        if (s) W[s.v][s.i].classList.add("cur");
        cur.seg = k;
      }
      var v = s ? s.v : verseAt(t);
      if (v !== cur.v && v >= 0) {
        var ov = elVersets.children[cur.v]; if (ov) ov.classList.remove("actif");
        var nv = elVersets.children[v]; nv.classList.add("actif"); cur.v = v;
        if (!aud.paused || attente) voir(nv);
      }
      if (stopAt !== null && t >= stopAt && !aud.paused) atteintFin();
    }
    requestAnimationFrame(maj);
  }
  function voir(el) {
    var r = el.getBoundingClientRect(), bas = innerHeight - ($(".barre").offsetHeight + 12);
    if (r.top < 70 || r.bottom > bas) el.scrollIntoView({ block: r.height > bas - 90 ? "start" : "center", behavior: reduit ? "auto" : "smooth" });
  }
  function majBouton() {
    var joue = !aud.paused || attente;
    btnJouer.textContent = joue ? "❚❚" : "▶"; btnJouer.setAttribute("aria-label", joue ? "Pause" : "Lecture");
  }

  /* ---------- commandes ---------- */
  btnJouer.addEventListener("click", function () {
    if (!aud.paused || attente) { stopAll(); return; }
    if (mode === "continu" && stopAt === null && unite === "normal" && cur.v >= 0 && aud.currentTime > 0.2) { clearPause(); pret(function () { aud.playbackRate = rate; aud.play(); }); }
    else start(cur.v >= 0 ? cur.v : 0);
  });
  $("#prec").addEventListener("click", function () { start((cur.v >= 0 ? cur.v : 0) - 1); });
  $("#suiv").addEventListener("click", function () { start((cur.v >= 0 ? cur.v : -1) + 1); });
  elVersets.addEventListener("click", function (e) {
    var m = e.target.closest(".mot"), n = e.target.closest(".num");
    if (m) playMot(+m.dataset.v, +m.dataset.i); else if (n) start(+n.dataset.v);
  });
  function radio(id, attr, val) { document.querySelectorAll(id + " button").forEach(function (b) { b.setAttribute("aria-checked", String(b.dataset[attr] === String(val))); }); }
  $("#g-vitesse").addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; rate = parseFloat(b.dataset.v); aud.playbackRate = rate; radio("#g-vitesse", "v", rate); sauve(); });
  $("#g-mode").addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; mode = b.dataset.m; stopAll(); radio("#g-mode", "m", mode); sauve(); });
  $("#btn-fr").addEventListener("click", function () { var on = document.body.classList.toggle("sans-fr"); this.setAttribute("aria-pressed", String(!on)); sauve(); });
  elSel.addEventListener("change", function () { charge(+elSel.value); });
  aud.addEventListener("play", majBouton); aud.addEventListener("pause", majBouton);
  aud.addEventListener("ended", stopAll);
  aud.addEventListener("waiting", function () { msg("Chargement du son…"); });
  aud.addEventListener("playing", function () { msg(""); });
  aud.addEventListener("error", function () { if (aud.getAttribute("src")) msg("Le son n’est pas disponible pour le moment. Vérifie ta connexion et réessaie."); });

  /* ---------- démarrage ---------- */
  if (pref.rate) rate = pref.rate; if (pref.mode) mode = pref.mode;
  if (pref.fr === false) { document.body.classList.add("sans-fr"); $("#btn-fr").setAttribute("aria-pressed", "false"); }
  radio("#g-vitesse", "v", rate); radio("#g-mode", "m", mode);
  fetchJson("data/index.json").then(function (idx) {
    idx.forEach(function (s) { var o = document.createElement("option"); o.value = s.n; o.textContent = s.n + " · " + s.nom + " (" + s.versets + (s.versets > 1 ? " versets)" : " verset)"); elSel.appendChild(o); });
    return charge(pref.n && idx.some(function (s) { return s.n === pref.n; }) ? pref.n : 1);
  }).catch(function (e) { msg("Impossible de charger la liste des sourates. (" + e.message + ")"); });
  requestAnimationFrame(maj);
  window.__lecture = { aud: aud, etat: function () { return { mode: mode, rate: rate, stopAt: stopAt, attente: attente, v: cur.v, seg: cur.seg, n: S && S.n }; } };
})();
