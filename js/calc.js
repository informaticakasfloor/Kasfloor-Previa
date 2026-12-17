/* Kasfloor: calculadora. Uso, área, placa, espessura e desenho; mostra a quantidade de placas (sem preço) e monta o pedido.
   Recebe o desenho da página inicial pelo endereço (?des=...&cores=...). Depende de site.js e sim.js. */
(function () {
  'use strict';
  var KF = window.KF, $ = KF.$, br = KF.br, num = KF.num;
  var st = { uso: 'play' };
  var USO = { play: 'Parquinho ou escola', cond: 'Condomínio', fit: 'Academia' };
  var USOMSG = { play: 'orçamento de piso para parquinho.', cond: 'orçamento de piso para condomínio.', fit: 'orçamento de piso para academia.' };
  function marca(id, v) { [].forEach.call($(id).children, function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-v')) === String(v)); }); }
  function grupo(id, fn) { $(id).addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) fn(b); }); }

  var sim = new KF.Sim($('cBoard'), { onChange: calc }), avisou = false;
  sim.desenhos($('cPat')); sim.cores($('cC1'), 1); sim.cores($('cC2'), 2); sim.cores($('cC3'), 3, true);
  $('cEsp').innerHTML = KF.ESPS.map(function (e) { return '<button class="chip" type="button" data-v="' + e + '" aria-pressed="false">' + e + ' mm</button>'; }).join('');

  var p = new URLSearchParams(location.search);
  if (USO[p.get('uso')]) st.uso = p.get('uso');
  sim.carrega(p);
  if (num(p.get('area'))) $('area').value = String(num(p.get('area'))).replace('.', ',');
  marca('cUso', st.uso); marca('cEsp', sim.S.mm); marca('cPlaca', sim.S.placa);

  grupo('cUso', function (b) { st.uso = b.getAttribute('data-v'); marca('cUso', st.uso); calc(); });
  grupo('cPlaca', function (b) { sim.setPlaca(parseFloat(b.getAttribute('data-v')), true); marca('cPlaca', sim.S.placa); calc(); });
  grupo('cEsp', function (b) { sim.setEsp(parseInt(b.getAttribute('data-v'), 10), true); marca('cEsp', sim.S.mm); calc(); });
  ['area', 'larg', 'comp'].forEach(function (i) { $(i).addEventListener('input', function () { if (i !== 'area') $('area').value = ''; else { $('larg').value = ''; $('comp').value = ''; } calc(); }); });
  $('altura').addEventListener('change', calc);

  function calc(s) {
    if (s && s.S && s.S.mexeu && !avisou) { avisou = true; KF.track('CustomizeProduct', { content_name: 'LP-CALC' }); }
    var S = sim.S, a = num($('area').value), l = num($('larg').value), c = num($('comp').value);
    if (!a && l && c) a = l * c;
    var placaTxt = sim.placaTxt() + ', ' + S.mm + ' mm', qtd = a ? Math.ceil(a / S.placa) : 0, alt = $('altura').value;
    $('alturaBox').hidden = (st.uso === 'fit');
    $('rUso').textContent = USO[st.uso];
    $('rArea').textContent = a ? br(a, a % 1 ? 1 : 0) + ' m²' + (l && c ? ' (' + br(l, l % 1 ? 1 : 0) + ' × ' + br(c, c % 1 ? 1 : 0) + ' m)' : '') : '–';
    $('rPlaca').textContent = placaTxt;
    $('rDes').textContent = S.mexeu ? sim.desc() : 'A definir';
    $('rTotal').textContent = qtd ? br(qtd) + (qtd === 1 ? ' placa' : ' placas') : '–';
    $('rNota').textContent = a ? 'O vendedor envia preço, frete e prazo pelo WhatsApp.' : 'Informe a área para ver a quantidade de placas.';
    var m = KF.INI + USOMSG[st.uso] + '\nÁrea: ' + (a ? br(a, a % 1 ? 1 : 0) + ' m²' : '') + '\nPlaca: ' + placaTxt + (qtd ? '\nQuantidade estimada: ' + br(qtd) + ' placas' : '') +
      (st.uso !== 'fit' && alt ? '\nBrinquedo mais alto: ' + alt : '') + (S.mexeu ? '\nDesenho: ' + sim.desc() : '') + '\nCidade: ';
    $('enviar').setAttribute('data-t', m); KF.ligar($('enviar'));
  }
  calc();
})();
