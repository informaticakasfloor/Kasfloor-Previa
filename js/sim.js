/* Kasfloor: simulador do piso em 3D (só CSS, sem biblioteca). Usado na página inicial e na calculadora.
   KF.Sim(board, {pat, c1, c2, c3, mm, onChange}) devolve o objeto do simulador. */
(function () {
  'use strict';
  var KF = window.KF, D = document, G = 8;
  var COLS = ['#2E8B57', '#9BD54B', '#FFC93C', '#2F6FB8', '#C8442E', '#1C1F1D'];
  var NAMES = ['Verde', 'Verde-claro', 'Amarelo', 'Azul', 'Vermelho', 'Preto'];
  var PATS = {
    xadrez: ['Xadrez', function (r, c, n) { return (r + c) % 2 === 0 ? 0 : (n === 3 && r % 2 ? 2 : 1); }],
    listras: ['Listras', function (r, c, n) { return c % n; }],
    caminho: ['Caminho', function (r, c, n) { var d = Math.abs(r - c); return n === 3 ? (d === 0 ? 2 : d === 1 ? 1 : 0) : (d <= 1 ? 1 : 0); }],
    moldura: ['Moldura', function (r, c, n) { var k = Math.min(r, c, G - 1 - r, G - 1 - c); return k === 0 ? 1 : (n === 3 && k === 1 ? 2 : 0); }],
    liso: ['Liso', function () { return 0; }]
  };
  var ESPS = [10, 15, 20, 25, 30, 40, 50];

  function Sim(board, o) {
    o = o || {};
    var S = { pat: 'xadrez', c1: 0, c2: 2, c3: -1, mm: 25, placa: 0.25, lay: [], bz: 45, mexeu: false }, self = this;
    function nc() { return S.c3 >= 0 ? 3 : 2; }
    function col(l) { return l === 0 ? S.c1 : l === 1 ? S.c2 : S.c3; }
    function gera() { S.lay = []; for (var i = 0; i < G * G; i++) S.lay.push(PATS[S.pat][1](Math.floor(i / G), i % G, nc())); }
    function desc() {
      var cs = [S.c1, S.c2].concat(S.c3 >= 0 ? [S.c3] : []).filter(function (v, i) { return S.pat !== 'liso' || i === 0; }).map(function (i) { return NAMES[i]; });
      var u = cs.filter(function (v, i) { return cs.indexOf(v) === i; });
      return PATS[S.pat][0] + ' · ' + (u.length > 1 ? u.slice(0, -1).join(', ') + ' e ' + u[u.length - 1] : u[0]);
    }

    /* tabuleiro */
    var s = '<i class="gnd"></i><i class="sx a"></i><i class="sx b"></i><i class="sy a"></i><i class="sy b"></i><i class="bot"></i>';
    for (var r = 0; r < G; r++) for (var c = 0; c < G; c++) s += '<button class="mt" type="button" tabindex="' + (r + c ? -1 : 0) + '" data-i="' + (r * G + c) + '" style="left:calc(var(--t)*' + c + ');top:calc(var(--t)*' + r + ')"></button>';
    board.innerHTML = '<div class="mbd">' + s + '</div>';
    board.setAttribute('role', 'group');
    var bd = board.firstChild, tiles = [].slice.call(board.querySelectorAll('.mt'));
    board.insertAdjacentHTML('afterend', '<div class="mrot"><button type="button" aria-label="Girar o piso para a esquerda">↺</button><button type="button" aria-label="Girar o piso para a direita">↻</button><span>ou arraste para girar</span></div>');
    var rot = board.nextElementSibling.querySelectorAll('button');

    function rotulo(t) { var i = +t.getAttribute('data-i'); t.setAttribute('aria-label', 'Placa da linha ' + (Math.floor(i / G) + 1) + ', coluna ' + (i % G + 1) + ': ' + NAMES[col(S.lay[i])] + '. Enter troca a cor.'); }
    function pinta(onda) {
      tiles.forEach(function (t) {
        var i = +t.getAttribute('data-i'); t.style.backgroundColor = COLS[col(S.lay[i])]; rotulo(t);
        if (onda && !KF.RM) { t.classList.remove('pop'); void t.offsetWidth; t.style.animationDelay = ((Math.floor(i / G) + i % G) * 26) + 'ms'; t.classList.add('pop'); }
      });
      board.setAttribute('aria-label', 'Simulação do piso: ' + desc() + ', ' + S.mm + ' mm. Use as setas para andar pelas placas.');
    }
    function espessura() { bd.style.setProperty('--bh', (4 + S.mm * .44).toFixed(1) + 'px'); } // ampliada para aparecer na tela
    function gira(d) { S.bz += d; bd.style.setProperty('--bz', S.bz + 'deg'); }
    function mudou() { S.mexeu = true; if (o.onChange) o.onChange(self); }
    /* o piso tem de caber inteiro na área, em qualquer giro: a maior largura é a diagonal do tabuleiro */
    function escala() {
      var T = parseFloat(getComputedStyle(bd).getPropertyValue('--t')) || 44, d = G * T * 1.4142, W = board.clientWidth, H = board.clientHeight;
      if (!W || !H) return;
      var k = Math.min(1.25, .94 * W / d, .96 * H / (d * .59 + 22));
      bd.style.setProperty('--k', Math.max(.35, k).toFixed(3));
    }
    if ('ResizeObserver' in window) new ResizeObserver(escala).observe(board); else addEventListener('resize', escala);

    /* toque numa placa troca só ela; setas andam pelo tabuleiro */
    tiles.forEach(function (t, k) {
      t.addEventListener('click', function () {
        if (board.dragged) return;
        S.lay[k] = (S.lay[k] + 1) % nc(); t.style.backgroundColor = COLS[col(S.lay[k])]; rotulo(t);
        if (!KF.RM) { t.classList.remove('pop'); void t.offsetWidth; t.style.animationDelay = '0ms'; t.classList.add('pop'); }
        mudou();
      });
      t.addEventListener('keydown', function (e) {
        var d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -G, ArrowDown: G }[e.key]; if (!d) return;
        var n = k + d; if (n < 0 || n >= G * G || (Math.abs(d) === 1 && Math.floor(n / G) !== Math.floor(k / G))) return;
        e.preventDefault(); t.tabIndex = -1; tiles[n].tabIndex = 0; tiles[n].focus();
      });
    });
    rot[0].addEventListener('click', function () { gira(30); });
    rot[1].addEventListener('click', function () { gira(-30); });
    (function () {
      var x0 = 0, on = false; board.dragged = false;
      board.addEventListener('pointerdown', function (e) { x0 = e.clientX; on = true; board.dragged = false; });
      board.addEventListener('pointermove', function (e) {
        if (!on) return; var dx = e.clientX - x0; if (!board.dragged && Math.abs(dx) < 6) return;
        if (!board.dragged) { board.dragged = true; try { board.setPointerCapture(e.pointerId); } catch (_) {} }
        x0 = e.clientX; gira(-dx * .5);
      });
      var fim = function () { on = false; setTimeout(function () { board.dragged = false; }, 0); };
      board.addEventListener('pointerup', fim); board.addEventListener('pointercancel', fim);
    })();

    /* controles: desenho e cores */
    this.desenhos = function (el) {
      el.innerHTML = Object.keys(PATS).map(function (k) { return '<button class="chip" type="button" data-v="' + k + '" aria-pressed="' + (k === S.pat) + '">' + PATS[k][0] + '</button>'; }).join('');
      el.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; S.pat = b.getAttribute('data-v'); marca(el, S.pat); gera(); pinta(true); mudou(); });
      this._pats = el;
    };
    this.cores = function (el, n, opcional) {
      function atual() { return n === 1 ? S.c1 : n === 2 ? S.c2 : S.c3; }
      el.innerHTML = (opcional ? '<button type="button" class="none" aria-pressed="' + (atual() < 0) + '" data-v="-1" aria-label="Nenhuma (só duas cores)" title="Nenhuma">✕</button>' : '') +
        COLS.map(function (c, i) { return '<button type="button" style="background:' + c + '" aria-label="' + NAMES[i] + '" title="' + NAMES[i] + '" aria-pressed="' + (i === atual()) + '" data-v="' + i + '"></button>'; }).join('');
      el.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; var v = +b.getAttribute('data-v'); if (n === 1) S.c1 = v; else if (n === 2) S.c2 = v; else S.c3 = v; marca(el, v); gera(); pinta(true); mudou(); });
      (this._sw = this._sw || {})[n] = el;
    };
    function marca(el, v) { [].forEach.call(el.children, function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-v')) === String(v)); }); }

    /* API */
    this.S = S; this.desc = desc;
    this.setEsp = function (mm, quieto) { S.mm = mm; espessura(); pinta(false); if (!quieto) mudou(); };
    this.setPlaca = function (p, quieto) { S.placa = p; if (!quieto) mudou(); };
    this.placaTxt = function () { return S.placa === 1 ? '100 × 100 cm' : '50 × 50 cm'; };
    // leva o desenho de uma página para a outra pelo endereço (nada fica gravado no navegador)
    this.query = function () {
      if (!S.mexeu) return 'esp=' + S.mm + '&placa=' + (S.placa === 1 ? 100 : 50); // sem desenho escolhido, leva só a espessura e a placa
      var q = 'des=' + S.pat + '&cores=' + [S.c1, S.c2, S.c3].join('.') + '&esp=' + S.mm + '&placa=' + (S.placa === 1 ? 100 : 50), base = S.lay.join('');
      gera(); var igual = S.lay.join('') === base; S.lay = base.split('').map(Number);
      return q + (igual ? '' : '&lay=' + base);
    };
    this.carrega = function (p) {
      var ok = false, cs = (p.get('cores') || '').split('.').map(Number), e = parseInt(p.get('esp'), 10), l = p.get('lay') || '';
      if (PATS[p.get('des')]) { S.pat = p.get('des'); ok = true; }
      if (cs.length === 3 && cs[0] >= 0 && cs[0] < 6 && cs[1] >= 0 && cs[1] < 6 && cs[2] >= -1 && cs[2] < 6) { S.c1 = cs[0]; S.c2 = cs[1]; S.c3 = cs[2]; ok = true; }
      if (ESPS.indexOf(e) >= 0) S.mm = e;
      if (p.get('placa') === '100') S.placa = 1; else if (p.get('placa') === '50') S.placa = 0.25;
      gera();
      if (new RegExp('^[0-' + (nc() - 1) + ']{' + (G * G) + '}$').test(l)) { S.lay = l.split('').map(Number); ok = true; }
      if (ok) S.mexeu = true;
      if (this._pats) marca(this._pats, S.pat);
      if (this._sw) { if (this._sw[1]) marca(this._sw[1], S.c1); if (this._sw[2]) marca(this._sw[2], S.c2); if (this._sw[3]) marca(this._sw[3], S.c3); }
      espessura(); pinta(false);
    };

    if (o.pat) S.pat = o.pat;
    gera(); espessura(); pinta(false); escala();
  }

  KF.Sim = Sim; KF.ESPS = ESPS;
})();
