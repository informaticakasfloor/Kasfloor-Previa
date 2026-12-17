/* Kasfloor: página inicial. Cenas 3D ligadas à rolagem (placa que vira piso; pneu que vira placa) e o "Monte seu piso".
   As cenas só gastam processamento enquanto estão na tela. Depende de site.js e sim.js. */
(function () {
  'use strict';
  var KF = window.KF, $ = KF.$, RM = KF.RM, D = document;
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function seg(p, a, b) { return clamp((p - a) / (b - a), 0, 1); }
  function eo(t) { return 1 - Math.pow(1 - t, 3); }
  function eio(t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function prog(sc) { var r = sc.getBoundingClientRect(), range = r.height - sc.firstElementChild.offsetHeight; return range > 4 ? clamp((76 - r.top) / range, 0, 1) : 0; }
  var FACES = '<i class="k"></i><i class="r"></i><i class="l"></i><i class="f"></i><i class="tp"></i>';
  var GRN = '#2E8B57', YEL = '#FFC93C';

  /* ---------- cena A: a placa do topo vira um piso inteiro ---------- */
  var A = { el: $('sceneA'), floor: $('floor'), tiles: [], lp: -1, mx: 0, my: 0, tx: 0, ty: 0, n: -1, vis: true };
  A.stage = A.el.firstElementChild;
  (function () {
    var N = 5, ord = [], r, c;
    for (r = 0; r < N; r++) for (c = 0; c < N; c++) {
      var sh = D.createElement('div'); sh.className = 'shd'; A.floor.appendChild(sh);
      var el = D.createElement('div'); el.className = 't3'; el.innerHTML = FACES; A.floor.appendChild(el);
      var d = Math.sqrt((r - 2) * (r - 2) + (c - 2) * (c - 2)), borda = (r === 0 || c === 0 || r === N - 1 || c === N - 1);
      var t = { el: el, sh: sh, r: r, c: c, centro: (r === 2 && c === 2), delay: .13 + d * .085 + ((r * 7 + c * 13) % 5) * .006, spin: ((r * 5 + c * 3) % 7 - 3) * 9, borda: borda, col: 0, fs: 0 };
      if (borda) ord.push(t);
      A.tiles.push(t);
    }
    ord.sort(function (a, b) { return Math.atan2(a.r - 2, a.c - 2) - Math.atan2(b.r - 2, b.c - 2); });
    ord.forEach(function (t, i) { t.fs = .67 + i / ord.length * .17; });
  })();
  function layA() {
    var W = A.stage.clientWidth, H = A.stage.clientHeight;
    A.W = W; A.H = H; A.mob = W < 900;
    A.s = Math.round(Math.min(W * .135, H * .15));
    A.floor.style.setProperty('--s', A.s + 'px'); A.floor.style.setProperty('--h', Math.round(A.s * .2) + 'px');
    A.lp = -1;
  }
  function updA(t) {
    var p = RM ? 0 : prog(A.el);
    A.mx += (A.tx - A.mx) * .06; A.my += (A.ty - A.my) * .06;
    if (p === A.lp && p > .34) return; A.lp = p;
    var s = A.s, W = A.W, H = A.H, m = A.mob, e1 = eio(seg(p, 0, .3)), vivo = RM ? 0 : 1 - e1;
    var fx = (m ? 0 : W * .23) * (1 - e1), fy = lerp(m ? H * .33 : H * .03, m ? H * .04 : -H * .01, e1) + Math.sin(t * 1.3) * 7 * vivo;
    var sc = lerp(2.6, 1, e1), rx = 62 - 5 * e1 + A.my * 5 * vivo, rz = -38 + 16 * seg(p, .2, 1) + A.mx * 9 * vivo + Math.sin(t * .5) * 2.5 * vivo;
    A.floor.style.transform = 'translate3d(' + fx.toFixed(1) + 'px,' + fy.toFixed(1) + 'px,0) rotateX(' + rx.toFixed(2) + 'deg) rotateZ(' + rz.toFixed(2) + 'deg) scale(' + sc.toFixed(3) + ')';
    var o = 1 - seg(p, .02, .16), hi = $('heroIn');
    hi.style.opacity = o; hi.style.transform = 'translateY(' + (-(1 - o) * 46).toFixed(1) + 'px)'; hi.style.pointerEvents = o < .4 ? 'none' : '';
    if (m) { var wo = (1 - o).toFixed(3); if (wo !== A.wo) { A.wo = wo; A.floor.parentNode.style.opacity = wo; } } else if (A.wo != null) { A.wo = null; A.floor.parentNode.style.opacity = ''; }
    $('hintA').style.opacity = 1 - seg(p, 0, .05);
    $('base').style.opacity = seg(p, .05, .2) * .9;
    var n = 0;
    for (var i = 0; i < A.tiles.length; i++) {
      var tl = A.tiles[i], l = tl.centro ? 1 : eo(seg(p, tl.delay, tl.delay + .22)), z = (1 - l) * s * 6, rot = (1 - l) * tl.spin, op = tl.centro ? 1 : seg(p, tl.delay, tl.delay + .04);
      if (l > .985) n++;
      if (tl.borda) { var f = seg(p, tl.fs, tl.fs + .09); z += Math.sin(Math.PI * f) * s * .75; rot += eio(f) * 90; var col = f > .5 ? 1 : 0;
        if (col !== tl.col) { tl.col = col; tl.el.style.setProperty('--c', col ? YEL : GRN); } }
      var tf = 'translate3d(' + (tl.c * s + 1) + 'px,' + (tl.r * s + 1) + 'px,' + z.toFixed(1) + 'px) rotateZ(' + rot.toFixed(1) + 'deg)';
      if (tf !== tl.tf) { tl.tf = tf; tl.el.style.transform = tf; }
      if (op !== tl.op) { tl.op = op; tl.el.style.setProperty('--o', op.toFixed(2)); }
      var so = tl.centro ? '0.8' : (l * l * .8).toFixed(2);
      if (so !== tl.so) { tl.so = so; tl.sh.style.opacity = so; }
      if (s !== tl.ss) { tl.ss = s; tl.sh.style.transform = 'translate3d(' + (tl.c * s) + 'px,' + (tl.r * s) + 'px,-1px)'; }
    }
    if (n !== A.n) { A.n = n; $('capN').textContent = n + (n === 1 ? ' placa' : ' placas'); $('capM').textContent = KF.br(n * .25, 2) + ' m² de piso'; }
    $('capA').style.opacity = seg(p, .1, .2);
    var e = seg(p, .86, .95), en = $('endA'); en.style.opacity = e; en.style.transform = 'translateY(' + ((1 - e) * 20).toFixed(1) + 'px)'; en.style.pointerEvents = e > .6 ? 'auto' : 'none';
  }
  addEventListener('mousemove', function (e) { A.tx = (e.clientX / innerWidth - .5) * 2; A.ty = (e.clientY / innerHeight - .5) * 2; }, { passive: true });

  /* ---------- cena B: pneu -> grânulos -> placa (pontos em 3D projetados num canvas) ---------- */
  var B = { el: $('sceneB'), cv: $('cvB'), vis: false, step: -1 };
  B.ctx = B.cv.getContext('2d');
  function gauss() { return (Math.random() + Math.random() + Math.random() + Math.random() - 2) * .9; }
  function initB() {
    var n = innerWidth < 900 ? 2600 : 5600, P = new Float32Array(n * 12), i, o, a, ph, cr, sr, u, v, k, q, hx = 1.08, hz = .2;
    for (i = 0; i < n; i++) { o = i * 12; a = Math.random() * 6.2832; ph = Math.random() * 6.2832; cr = Math.cos(ph); sr = Math.sin(ph);
      cr = (cr < 0 ? -1 : 1) * Math.pow(Math.abs(cr), .55); sr = (sr < 0 ? -1 : 1) * Math.pow(Math.abs(sr), .55);
      P[o] = (1 + .34 * cr) * Math.cos(a); P[o + 1] = (1 + .34 * cr) * Math.sin(a); P[o + 2] = .46 * sr;
      P[o + 3] = gauss() * 1.5; P[o + 4] = gauss() * .62 - .1; P[o + 5] = gauss() * 1.1;
      u = Math.random() * 2 - 1; v = Math.random() * 2 - 1; k = Math.random();
      if (k < .6) { P[o + 6] = u * hx; P[o + 7] = v * hx; P[o + 8] = hz; q = (Math.abs(u * 4 - Math.round(u * 4)) < .07 || Math.abs(v * 4 - Math.round(v * 4)) < .07) ? .55 : 1; }
      else if (k < .66) { P[o + 6] = u * hx; P[o + 7] = v * hx; P[o + 8] = -hz; q = .4; }
      else { var sd = (Math.random() * 4) | 0, w = (Math.random() * 2 - 1) * hz;
        if (sd === 0) { P[o + 6] = u * hx; P[o + 7] = -hx; q = .72; } else if (sd === 1) { P[o + 6] = u * hx; P[o + 7] = hx; q = .45; }
        else if (sd === 2) { P[o + 6] = hx; P[o + 7] = u * hx; q = .58; } else { P[o + 6] = -hx; P[o + 7] = u * hx; q = .5; }
        P[o + 8] = w; }
      P[o + 9] = Math.random() * .15;
      P[o + 10] = ((cr > .55 && (((a * 9.55) | 0) % 2 === 0 || Math.abs(sr) < .12)) ? .42 : (cr < -.5 ? .6 : 1)) * (.72 + Math.random() * .28);
      P[o + 11] = q * (.8 + Math.random() * .2);
    }
    B.hx = hx; B.hz = hz;
    B.P = P; B.n = n; B.thr = new Float32Array(n); for (i = 0; i < n; i++) B.thr[i] = Math.random();
    B.blk = []; B.grn = []; for (i = 0; i < 14; i++) { var g = i / 13; B.blk.push('rgb(' + Math.round(20 + g * 84) + ',' + Math.round(21 + g * 86) + ',' + Math.round(23 + g * 88) + ')'); B.grn.push('rgb(' + Math.round(14 + g * 50) + ',' + Math.round(52 + g * 118) + ',' + Math.round(34 + g * 72) + ')'); }
  }
  function layB() { var r = B.cv.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1); B.w = r.width; B.h = r.height; B.cv.width = Math.round(r.width * d); B.cv.height = Math.round(r.height * d); B.d = d; }
  function updB(t) {
    var p = RM ? 1 : prog(B.el), c = B.ctx, w = B.w, h = B.h, P = B.P, n = B.n, m = Math.min(w, h), DD = 4.4, F = m * 1.42, cxp = w / 2, cyp = h * .5, sz0 = Math.max(1.7, m * .0058);
    c.setTransform(B.d, 0, 0, B.d, 0, 0); c.clearRect(0, 0, w, h);
    var K = eio(seg(p, .5, .84)), K3 = seg(p, .78, .97);
    var ax = lerp(-.28, -1.0, K), ay = (1 - K) * (t * .4 + p * 5), az = K * (.55 + t * .1 + p * 1.4);
    var sx = Math.sin(ax), cx = Math.cos(ax), sy = Math.sin(ay), cy = Math.cos(ay), sz = Math.sin(az), cz = Math.cos(az);
    var g = c.createRadialGradient(cxp, cyp + m * .4, 0, cxp, cyp + m * .4, m * .42); g.addColorStop(0, 'rgba(0,0,0,.16)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    c.save(); c.translate(0, (cyp + m * .4) * (1 - .22)); c.scale(1, .22); c.fillStyle = g; c.fillRect(cxp - m * .5, cyp + m * .4 - m * .5, m, m); c.restore();
    if (K3 > 0) {
      var hx = B.hx, hz = B.hz, V = [], FC = [[0, 1, 2, 3, 0, 0, -1], [4, 5, 6, 7, 0, 0, 1], [0, 1, 5, 4, 0, -1, 0], [2, 3, 7, 6, 0, 1, 0], [1, 2, 6, 5, 1, 0, 0], [0, 3, 7, 4, -1, 0, 0]], j, q;
      for (j = 0; j < 8; j++) { var vx = (j === 1 || j === 2 || j === 5 || j === 6) ? hx : -hx, vy = (j === 2 || j === 3 || j === 6 || j === 7) ? hx : -hx, vz = j > 3 ? hz : -hz;
        var a1 = vx * cz - vy * sz, b1 = vx * sz + vy * cz, a2 = a1 * cy + vz * sy, c2 = -a1 * sy + vz * cy, b3 = b1 * cx - c2 * sx, c3 = b1 * sx + c2 * cx, ff = F / (DD - c3); V.push([cxp + a2 * ff, cyp - b3 * ff]); }
      c.globalAlpha = eio(K3) * .96;
      for (j = 0; j < 6; j++) { q = FC[j]; var nx = q[4] * cz - q[5] * sz, ny = q[4] * sz + q[5] * cz, nx2 = nx * cy + q[6] * sy, nz2 = -nx * sy + q[6] * cy, ny3 = ny * cx - nz2 * sx, nz3 = ny * sx + nz2 * cx;
        if (nz3 <= 0.02) continue;
        var lum = clamp(.38 + .62 * Math.max(0, (-.25 * nx2 + .55 * ny3 + .8 * nz3)), 0, 1);
        c.fillStyle = 'rgb(' + Math.round(20 + lum * 30) + ',' + Math.round(64 + lum * 84) + ',' + Math.round(42 + lum * 50) + ')';
        c.beginPath(); c.moveTo(V[q[0]][0], V[q[0]][1]); c.lineTo(V[q[1]][0], V[q[1]][1]); c.lineTo(V[q[2]][0], V[q[2]][1]); c.lineTo(V[q[3]][0], V[q[3]][1]); c.closePath(); c.fill(); }
      c.globalAlpha = 1;
    }
    for (var i = 0; i < n; i++) { var o = i * 12, d = P[o + 9], k1 = eio(seg(p - d, .22, .46)), k2 = eio(seg(p - d, .5, .8)), x, y, z, sol;
      if (k2 > 0) { x = lerp(P[o + 3], P[o + 6], k2); y = lerp(P[o + 4], P[o + 7], k2); z = lerp(P[o + 5], P[o + 8], k2); sol = 1 - k2; }
      else { x = lerp(P[o], P[o + 3], k1); y = lerp(P[o + 1], P[o + 4], k1); z = lerp(P[o + 2], P[o + 5], k1); sol = k1; }
      if (sol > 0) { x += Math.sin(t * 1.1 + i) * .06 * sol; y += Math.cos(t * .9 + i * 1.7) * .06 * sol; }
      var x1 = x * cz - y * sz, y1 = x * sz + y * cz, x2 = x1 * cy + z * sy, z2 = -x1 * sy + z * cy, y3 = y1 * cx - z2 * sx, z3 = y1 * sx + z2 * cx;
      var dep = DD - z3, f = F / dep, px = cxp + x2 * f, py = cyp - y3 * f, size = sz0 * DD / dep * (1 + .35 * k2);
      var sh = clamp(lerp(P[o + 10], P[o + 11], k2) * (.6 + z3 * .24), 0, 1), idx = (sh * 13) | 0, th = B.thr[i];
      c.fillStyle = (K3 > th && th < .93) ? B.grn[idx] : B.blk[idx];
      c.fillRect(px - size / 2, py - size / 2, size, size);
    }
    var stp = p < .26 ? 0 : p < .64 ? 1 : 2;
    if (stp !== B.step && !RM) { B.step = stp; [].forEach.call($('stepsB').children, function (li, i) { li.classList.toggle('on', i === stp); }); $('stepsB').setAttribute('data-n', (stp + 1) + ' / 3'); }
  }

  /* ---------- obras: leve paralaxe ---------- */
  var works = [].slice.call(D.querySelectorAll('#works img')), visW = false;
  function updW() { var vh = innerHeight; works.forEach(function (im, i) { var r = im.parentNode.getBoundingClientRect(); if (r.bottom < 0 || r.top > vh) return;
    var k = ((r.top + r.height / 2) - vh / 2) / vh; im.style.transform = 'translate3d(0,' + (-8 + k * (i % 2 ? -7 : 7)).toFixed(2) + '%,0)'; }); }

  /* ---------- laço de animação: só roda com alguma cena na tela e com a aba visível ---------- */
  var raf = 0;
  function tick(now) {
    raf = 0; var t = now / 1000;
    if (A.vis) updA(t); if (B.vis) updB(t); if (visW) updW();
    if ((A.vis || B.vis || visW) && !D.hidden) raf = requestAnimationFrame(tick);
  }
  function kick() { if (!raf && !RM) raf = requestAnimationFrame(tick); }
  function medir() { layA(); layB(); if (RM) { updA(0); updB(0); } else kick(); }
  addEventListener('resize', medir);
  D.addEventListener('visibilitychange', kick);
  if ('IntersectionObserver' in window) {
    var cenas = new IntersectionObserver(function (es) { es.forEach(function (e) {
      if (e.target === A.el) A.vis = e.isIntersecting; else if (e.target === B.el) B.vis = e.isIntersecting; else visW = e.isIntersecting;
    }); kick(); }, { rootMargin: '10% 0px' });
    cenas.observe(A.el); cenas.observe(B.el); if ($('works')) cenas.observe($('works'));
  } else { B.vis = true; visW = true; }

  /* ---------- título em palavras e contador ---------- */
  function split(el) { var i = 0; (function w(node) { [].slice.call(node.childNodes).forEach(function (ch) {
    if (ch.nodeType === 3) { var fr = D.createDocumentFragment(); ch.nodeValue.split(/(\s+)/).forEach(function (tk) {
      if (!tk) return; if (/^\s+$/.test(tk)) { fr.appendChild(D.createTextNode(' ')); return; }
      var o = D.createElement('span'); o.className = 'w'; var s = D.createElement('span'); s.style.setProperty('--i', i++); s.textContent = tk; o.appendChild(s); fr.appendChild(o); });
      node.replaceChild(fr, ch); }
    else if (ch.nodeType === 1) w(ch); }); })(el); }
  if (!RM) split($('h1'));

  /* ---------- Monte seu piso ---------- */
  var sim = new KF.Sim($('mBoard'), { onChange: mudou }), avisou = false, auto = true;
  sim.desenhos($('mPat')); sim.cores($('mC1'), 1); sim.cores($('mC2'), 2); sim.cores($('mC3'), 3, true);
  $('espT').innerHTML = KF.ESPS.map(function (e) { return '<span>' + e + '</span>'; }).join('');
  function atual() {
    $('espMM').textContent = sim.S.mm; $('mDesc').textContent = sim.desc();
    $('espR').setAttribute('aria-valuetext', sim.S.mm + ' milímetros');
    $('mGo').setAttribute('data-t', KF.INI + 'um orçamento deste piso:\nDesenho: ' + sim.desc() + '\nEspessura: ' + sim.S.mm + ' mm\nPlaca: ' + sim.placaTxt() + '\nCidade: \nÁrea aproximada (m²): ');
    KF.ligar($('mGo'));
    $('mCalc').href = 'calculadora/?' + sim.query();
  }
  function mudou() { atual(); if (!avisou) { avisou = true; KF.track('CustomizeProduct', { content_name: 'LP-SIM' }); } }
  function setEsp(i, quieto) { $('espR').value = i; sim.setEsp(KF.ESPS[i], quieto); if (quieto) atual(); }
  $('espR').addEventListener('input', function () { auto = false; setEsp(parseInt(this.value, 10)); });
  $('mPlaca').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return;
    [].forEach.call(this.children, function (x) { x.setAttribute('aria-pressed', x === b); }); sim.setPlaca(parseFloat(b.getAttribute('data-v'))); });
  $('mBoard').addEventListener('pointerdown', function () { auto = false; });
  setEsp(3, true);
  // quando a seção aparece, a espessura vai de 10 a 50 e volta, para mostrar que mexe
  if (!RM && 'IntersectionObserver' in window) {
    var once = new IntersectionObserver(function (es) { es.forEach(function (e) { if (!e.isIntersecting) return; once.unobserve(e.target);
      if (e.target.id === 'monte' && auto) { setEsp(0, true); setTimeout(function () { if (auto) setEsp(6, true); }, 650); setTimeout(function () { if (auto) setEsp(3, true); }, 1600); }
      if (e.target.id === 'cnt') { var t0 = performance.now(); (function up(now) { var k = clamp((now - t0) / 1100, 0, 1); e.target.textContent = Math.round(22 * eo(k)); if (k < 1) requestAnimationFrame(up); })(t0); }
    }); }, { threshold: .3 });
    once.observe($('monte')); once.observe($('cnt'));
  }
  $('quick').addEventListener('submit', function (e) { e.preventDefault(); var a = KF.num($('quickArea').value); location.href = 'calculadora/?' + sim.query() + (a ? '&area=' + a : ''); });

  initB(); medir();
})();
