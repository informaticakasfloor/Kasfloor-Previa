/* Kasfloor: comum a todas as páginas. Menu, link do rodízio, cookies, Pixel da Meta, Google Ads, formulário e mapa.
   A configuração fica em js/config.js (gerado pelo build.py). Sem dependências. */
(function () {
  'use strict';
  var CFG = window.KF_CFG || { PREVIA: true };
  var D = document, $ = function (i) { return D.getElementById(i); };
  var RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  if (RM) D.documentElement.classList.add('rm');
  var ROTA = '/orcamento.php'; // rodízio de vendedoras + planilha (não muda)
  var INI = 'Olá! Vim pelo site da Kasfloor e quero ';

  function num(v) { v = parseFloat(String(v || '').replace(/[^0-9.,]/g, '').replace(',', '.')); return isFinite(v) && v > 0 ? v : 0; }
  function br(n, d) { return n.toLocaleString('pt-BR', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); }
  function limpa(s, n) { return String(s || '').replace(/[<>\u0000-\u001F]/g, ' ').trim().slice(0, n); }

  /* ---------- link do rodízio (mesma regra do site no ar) ---------- */
  var U = ''; try { U = (new URLSearchParams(location.search).get('utm_content') || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 20); } catch (e) {}
  function link(o, t) { if (U) { o = o + '-' + U; t = t + '\n(Anúncio: ' + U + ')'; } return ROTA + '?o=' + encodeURIComponent(o) + '&t=' + encodeURIComponent(t); }

  /* ---------- medição: só existe depois do "Aceitar" e fora da prévia ---------- */
  function track(ev, d, id) { if (!window.fbq) return false; if (id) window.fbq('track', ev, d || {}, { eventID: id }); else window.fbq('track', ev, d || {}); return true; }
  function contato(o) {
    var id = 'kf' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
    // Contato conta todo clique; Lead conta uma vez por visita (fica perto do número de pessoas)
    if (track('Contact', { content_name: o }, id + '-c')) {
      var ja = false; try { ja = sessionStorage.getItem('kf_lead') === '1'; } catch (x) {}
      if (!ja && track('Lead', { content_name: o }, id + '-l')) { try { sessionStorage.setItem('kf_lead', '1'); } catch (x) {} }
    }
    if (window.gtag && CFG.GADS_ID && CFG.GADS_LABEL) window.gtag('event', 'conversion', { send_to: CFG.GADS_ID + '/' + CFG.GADS_LABEL });
  }

  /* ---------- botões de orçamento (.js-orc com data-o = código e data-t = mensagem) ---------- */
  function ligar(a) {
    if (!CFG.PREVIA) a.href = link(a.getAttribute('data-o'), a.getAttribute('data-t'));
    if (a._on) return; a._on = true;
    a.addEventListener('click', function (ev) {
      if (!CFG.PREVIA) { contato(a.getAttribute('data-o')); return; }
      ev.preventDefault();
      mostra(a.getAttribute('data-o') + (U ? '-' + U : ''), a.getAttribute('data-t'));
    });
  }
  function mostra(cod, msg) { $('pvCode').textContent = cod; $('pvMsg').textContent = msg; var d = $('pv'); if (d.showModal) d.showModal(); else d.setAttribute('open', ''); }
  if ($('pvClose')) $('pvClose').addEventListener('click', function () { var d = $('pv'); if (d.close) d.close(); else d.removeAttribute('open'); });
  [].forEach.call(D.querySelectorAll('.js-orc'), ligar);

  /* ---------- menu e barra de rolagem ---------- */
  var burger = $('burger'), nav = $('nav'), bar = $('bar');
  if (burger) burger.addEventListener('click', function () { var o = nav.classList.toggle('open'); burger.setAttribute('aria-expanded', o); burger.setAttribute('aria-label', o ? 'Fechar menu' : 'Abrir menu'); });
  function rola() { var mx = D.documentElement.scrollHeight - innerHeight; bar.style.transform = 'scaleX(' + (mx > 0 ? Math.min(1, Math.max(0, scrollY / mx)) : 0).toFixed(4) + ')'; }
  if (bar) { addEventListener('scroll', rola, { passive: true }); addEventListener('resize', rola); rola(); }

  /* ---------- entrada dos blocos ao rolar ---------- */
  if (!RM && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { threshold: .12, rootMargin: '0px 0px -6% 0px' });
    [].forEach.call(D.querySelectorAll('main .head,main .path,main .doc,main .step,main .works figure,main .quick>div,main .fab>*,main .facts>div,main .kitg figure,main .mctl,main .rel a'), function (el) {
      var k = [].indexOf.call(el.parentNode.children, el); el.style.setProperty('--d', (Math.min(k, 5) * .08) + 's'); el.classList.add('rv'); io.observe(el);
    });
  }

  /* ---------- mapa: só carrega do Google quando a pessoa pede ---------- */
  var mb = $('mapBtn');
  if (mb) mb.addEventListener('click', function () {
    var f = D.createElement('iframe'); f.title = mb.getAttribute('data-title'); f.loading = 'lazy'; f.referrerPolicy = 'no-referrer-when-downgrade'; f.src = mb.getAttribute('data-src');
    mb.parentNode.replaceChild(f, mb);
  });

  /* ---------- formulário de proposta por e-mail (Kit Condomínio) ---------- */
  var pf = $('pform');
  if (pf) {
    if (!CFG.PREVIA && !CFG.FORM_URL) { $('proposta').hidden = true; } // sem endereço configurado, a seção não aparece
    pf.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var m = $('pmsg'), v = function (n) { return limpa(pf.elements[n].value, n === 'mensagem' ? 1500 : 100); };
      var areas = [].filter.call(pf.querySelectorAll('input[name="areas[]"]'), function (c) { return c.checked; }).map(function (c) { return c.value; });
      m.className = 'msg';
      if (!v('nome') || !v('empresa') || !v('cidade') || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v('email'))) { m.textContent = 'Preencha nome, empresa, e-mail e cidade.'; m.className = 'msg err'; return; }
      if (CFG.PREVIA) {
        mostra('LP-KIT-FORM (e-mail)', 'Nome: ' + v('nome') + '\nEmpresa: ' + v('empresa') + '\nE-mail: ' + v('email') + '\nTelefone: ' + v('telefone') + '\nCidade: ' + v('cidade') + '\nÁreas: ' + areas.join(', ') + '\nPrevisão da obra: ' + v('previsao') + '\nMensagem: ' + v('mensagem'));
        return;
      }
      var b = $('penviar'); b.disabled = true; m.textContent = 'Enviando…';
      var fd = new FormData(pf); fd.append('origem', 'LP-KIT-FORM' + (U ? '-' + U : ''));
      fetch(CFG.FORM_URL, { method: 'POST', body: fd, credentials: 'same-origin' }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok && j && j.ok, j: j }; }); })
        .then(function (r) {
          b.disabled = false;
          if (r.ok) { pf.reset(); m.textContent = 'Recebemos o seu pedido. Um vendedor responde por e-mail.'; m.className = 'msg ok'; contato('LP-KIT-FORM'); }
          else { m.textContent = (r.j && r.j.erro) || 'Não foi possível enviar agora. Use o botão do WhatsApp.'; m.className = 'msg err'; }
        }).catch(function () { b.disabled = false; m.textContent = 'Não foi possível enviar agora. Use o botão do WhatsApp.'; m.className = 'msg err'; });
    });
  }

  /* ---------- cookies, Pixel da Meta e Google Ads ---------- */
  (function () {
    var box = $('kfck'), K = 'kf_cookies'; if (!box) return;
    function ler() { try { return localStorage.getItem(K); } catch (e) { return null; } }
    function gravar(v) { try { localStorage.setItem(K, v); } catch (e) {} }
    function carregar() {
      if (CFG.PREVIA) return; // na prévia nada é carregado
      if (/^\d{10,20}$/.test(CFG.PIXEL_ID || '') && !window.fbq) {
        var n = window.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
        if (!window._fbq) window._fbq = n; n.push = n; n.loaded = true; n.version = '2.0'; n.queue = [];
        var t = D.createElement('script'); t.async = true; t.src = 'https://connect.facebook.net/en_US/fbevents.js'; D.head.appendChild(t);
        window.fbq('init', CFG.PIXEL_ID); window.fbq('track', 'PageView');
      }
      if (/^AW-\d+$/.test(CFG.GADS_ID || '') && !window.gtag) {
        var s = D.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + CFG.GADS_ID; D.head.appendChild(s);
        window.dataLayer = window.dataLayer || []; window.gtag = function () { window.dataLayer.push(arguments); }; window.gtag('js', new Date()); window.gtag('config', CFG.GADS_ID);
      }
    }
    var c = ler(); if (c === 'sim') carregar(); else if (c !== 'nao') box.style.display = 'block';
    $('kfckSim').addEventListener('click', function () { gravar('sim'); box.style.display = 'none'; carregar(); });
    $('kfckNao').addEventListener('click', function () { gravar('nao'); box.style.display = 'none'; });
  })();

  window.KF = { CFG: CFG, $: $, RM: RM, INI: INI, num: num, br: br, limpa: limpa, ligar: ligar, track: track, ROOT: D.documentElement.getAttribute('data-root') || '' };
})();
