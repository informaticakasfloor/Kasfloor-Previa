#!/usr/bin/env python3
"""Kasfloor: teste automático do site. Rodar antes de publicar:  python3 tests/smoke.py [previa|producao]
Sobe um servidor local, abre todas as páginas no computador (1440 px) e no celular (390 px) e confere o que não pode quebrar."""
import asyncio, functools, http.server, os, re, sys, threading
from playwright.async_api import async_playwright

MODO = sys.argv[1] if len(sys.argv) > 1 else 'previa'
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = RAIZ if MODO == 'previa' else os.path.join(RAIZ, '_producao')
PAGINAS = ['', 'kit-condominio/', 'piso-para-escola/', 'piso-para-condominio/', 'piso-para-academia/', 'piso-para-quadra/',
           'revestimento-acustico/', 'anilhas-e-halteres/', 'normas/', 'calculadora/']
PROIBIDO = [r'R\$', r'A preencher', r'isolamento acústico', r'antichama', r'não propaga', r'\bdecib', r'\bdB\b', r'maior fabricante',
            r'frete grátis', r'pedido mínimo', r'845\b', r'\braspa', r'garantia de \d']
CONTRASTE = r"""() => {
  const lum = c => { const a = c.map(v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }); return .2126*a[0] + .7152*a[1] + .0722*a[2]; };
  const parse = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(',').map(parseFloat); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
  const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const t = w.currentNode.nodeValue.trim(); if (!t) continue;
    const el = w.currentNode.parentElement; const cs = getComputedStyle(el);
    if (!el.offsetParent || cs.visibility === 'hidden' || el.closest('dialog,[aria-hidden=true],#kfck,.skip,figure,.path .ph,.sceneA,.kitg')) continue;
    let bg = null, img = false, op = 1, e = el;
    while (e) { const s = getComputedStyle(e); op *= +s.opacity; if (s.backgroundImage !== 'none') img = true; const b = parse(s.backgroundColor); if (!bg && b && b[3] > .95) bg = b; e = e.parentElement; }
    if (img || op < .05) continue; if (!bg) bg = [255, 255, 255, 1];
    const fg = parse(cs.color); if (!fg) continue;
    const a = fg[3] * op; const f = [0, 1, 2].map(i => fg[i] * a + bg[i] * (1 - a));
    const L1 = lum(f), L2 = lum(bg); const r = (Math.max(L1, L2) + .05) / (Math.min(L1, L2) + .05);
    const px = parseFloat(cs.fontSize), big = px >= 24 || (px >= 18.66 && +cs.fontWeight >= 700);
    if (r < (big ? 3 : 4.5)) out.push(r.toFixed(2) + ' "' + t.slice(0, 28) + '" (' + el.tagName.toLowerCase() + ')');
  }
  return [...new Set(out)];
}"""
CABE = """(id) => { const b = document.getElementById(id), v = b.closest('.mview').getBoundingClientRect(), m = b.getBoundingClientRect(); let l = 1e9, r = -1e9, t = 1e9, bo = -1e9;
  b.querySelectorAll('.mt, .sx, .sy').forEach(e => { const q = e.getBoundingClientRect(); l = Math.min(l, q.left); r = Math.max(r, q.right); t = Math.min(t, q.top); bo = Math.max(bo, q.bottom); });
  return Math.round(Math.min(l - v.left, v.right - r, t - v.top, m.bottom - bo)); }"""


async def cabe(page, idb, pg, nome):
    """O piso 3D tem de aparecer inteiro (sem cantos cortados), parado e depois de girar."""
    await page.evaluate("(i) => document.getElementById(i).scrollIntoView({block: 'center'})", idb); await page.wait_for_timeout(500)
    for passo in ('parado', 'girado'):
        sobra = await page.evaluate(CABE, idb)
        if sobra < 2: falha(pg, f'{nome}: o piso 3D está cortado ({passo}, sobra {sobra} px)')
        await page.evaluate("(i) => document.getElementById(i).closest('.mview').querySelector('.mrot button').click()", idb); await page.wait_for_timeout(600)


CHROME = os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
falhas = []


def falha(pg, msg):
    falhas.append(f'[{pg or "início"}] {msg}'); print('  FALHA', pg or 'início', '-', msg)


class Quieto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def main():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quieto, directory=PASTA))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_port}/'
    titulos, descs = {}, {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME if os.path.exists(CHROME) else None)
        for nome, vp, mob in [('computador', {'width': 1440, 'height': 900}, False), ('celular', {'width': 390, 'height': 844}, True)]:
            ctx = await b.new_context(viewport=vp, is_mobile=mob, has_touch=mob)
            # nada de fora entra no teste (fontes, pixel, mapa): o site tem de funcionar sozinho
            await ctx.route(lambda u: not u.startswith(base), lambda r: r.abort())
            for pg in PAGINAS:
                page = await ctx.new_page(); erros = []
                page.on('pageerror', lambda e: erros.append(str(e)))
                page.on('console', lambda m: erros.append(m.text) if m.type == 'error' and 'net::ERR_FAILED' not in m.text else None)
                page.on('response', lambda r: erros.append(f'HTTP {r.status} {r.url}') if r.status >= 400 else None)
                page.on('request', lambda r: erros.append('pedido a terceiros: ' + r.url) if not r.url.startswith(base) and not r.url.startswith('data:') else None)
                await page.goto(base + pg, wait_until='load'); await page.wait_for_timeout(500)
                if await page.is_visible('#kfck'): await page.click('#kfckNao')
                txt = await page.evaluate('document.body.innerText')
                html_ = await page.content()
                for pat in PROIBIDO:
                    if re.search(pat, txt, re.I): falha(pg, f'{nome}: texto proibido "{pat}"')
                if await page.evaluate('document.documentElement.scrollWidth > innerWidth + 1'): falha(pg, f'{nome}: rola para o lado')
                if await page.evaluate("document.querySelectorAll('h1').length") != 1: falha(pg, f'{nome}: precisa de exatamente 1 h1')
                sem = await page.evaluate("[...document.images].filter(i => !i.hasAttribute('alt') || !i.width || !i.height || (i.complete && !i.naturalWidth)).map(i => i.currentSrc || i.src)")
                if sem: falha(pg, f'{nome}: imagem sem alt, sem tamanho ou quebrada: {sem[:3]}')
                ids = await page.evaluate("(() => { const s = {}, d = []; document.querySelectorAll('[id]').forEach(e => { if (s[e.id]) d.push(e.id); s[e.id] = 1; }); return d; })()")
                if ids: falha(pg, f'{nome}: id repetido {ids}')
                semnome = await page.evaluate("[...document.querySelectorAll('a,button,input,select,textarea')].filter(e => e.offsetParent && !(e.innerText || '').trim() && !e.getAttribute('aria-label') && !e.getAttribute('aria-labelledby') && !e.closest('label') && !e.title && !(e.id && document.querySelector('label[for=\"' + e.id + '\"]')) && !e.querySelector('img[alt]:not([alt=\"\"])')).map(e => e.outerHTML.slice(0, 80))")
                if semnome: falha(pg, f'{nome}: controle sem nome acessível: {semnome[:3]}')
                await page.add_style_tag(content='*,*::before,*::after{transition:none!important;animation:none!important}')
                await page.evaluate("document.querySelectorAll('.rv').forEach(e => e.classList.add('in'))")
                fraco = await page.evaluate(CONTRASTE)
                if fraco: falha(pg, f'{nome}: texto com pouco contraste: {fraco[:4]}')
                # links internos têm de existir
                for h in set(await page.evaluate("[...document.querySelectorAll('a[href]')].map(a => a.href)")):
                    if h.startswith(base):
                        rel = h[len(base):].split('#')[0].split('?')[0]
                        if rel.startswith('orcamento.php'): continue
                        alvo = os.path.join(PASTA, rel, 'index.html') if rel == '' or rel.endswith('/') else os.path.join(PASTA, rel)
                        if not os.path.exists(alvo): falha(pg, f'link quebrado: {rel}')
                # todo botão de orçamento tem código e mensagem
                for o, t, href in await page.evaluate("[...document.querySelectorAll('.js-orc')].map(a => [a.dataset.o, a.dataset.t, a.getAttribute('href')])"):
                    if not re.match(r'^LP-[A-Z]+$', o or '') or not (t or '').startswith('Olá!'): falha(pg, f'botão de orçamento sem código ou mensagem: {o}')
                    if MODO == 'producao' and not (href or '').startswith('/orcamento.php?o=' + o): falha(pg, f'botão {o} não aponta para o rodízio')
                if nome == 'computador':
                    t = await page.title(); d = await page.get_attribute('meta[name=description]', 'content') or ''
                    if t in titulos.values(): falha(pg, 'título repetido')
                    if d in descs.values() or not 70 <= len(d) <= 220: falha(pg, f'descrição repetida ou fora do tamanho ({len(d)})')
                    titulos[pg] = t; descs[pg] = d
                    robots = await page.get_attribute('meta[name=robots]', 'content')
                    if (MODO == 'previa') != ('noindex' in robots): falha(pg, f'robots errado para {MODO}: {robots}')
                    if MODO == 'producao' and (await page.get_attribute('link[rel=canonical]', 'href')) != 'https://kasfloor.com.br/' + pg: falha(pg, 'canonical errado')
                    if 'fbevents' in html_ or 'gtag/js' in html_: falha(pg, 'rastreador carregou sem o Aceitar')

                # ---- página inicial: simulador ----
                if pg == '':
                    await page.evaluate("document.getElementById('monte').scrollIntoView()"); await page.wait_for_timeout(2300)
                    await cabe(page, 'mBoard', pg, nome)
                    await page.click('#mPat [data-v=listras]'); await page.click('#mC3 [data-v="3"]')
                    await page.evaluate("const r = document.getElementById('espR'); r.value = 6; r.dispatchEvent(new Event('input'))")
                    if await page.locator('#mPlaca').count(): falha(pg, 'o tamanho da placa voltou para o simulador da página inicial (não muda o desenho)')
                    msg = await page.get_attribute('#mGo', 'data-t')
                    for parte in ['Desenho: Listras · Verde, Amarelo e Azul', 'Espessura: 50 mm']:
                        if parte not in msg: falha(pg, f'{nome}: mensagem do simulador sem "{parte}"')
                    if (await page.text_content('#espMM')) != '50': falha(pg, f'{nome}: número da espessura não mudou')
                    bh = await page.evaluate("getComputedStyle(document.querySelector('#mBoard .mbd')).getPropertyValue('--bh')")
                    if bh.strip() != '26.0px': falha(pg, f'{nome}: lateral do piso não acompanhou a espessura ({bh})')
                    cor = await page.evaluate("document.querySelector('#mBoard .mt[data-i=\"2\"]').style.backgroundColor")
                    if cor != 'rgb(47, 111, 184)': falha(pg, f'{nome}: placa não pintou de azul ({cor})')
                    # teclado: Enter numa placa troca a cor; seta anda
                    await page.focus('#mBoard .mt[data-i="0"]'); await page.keyboard.press('Enter')
                    if await page.evaluate("document.querySelector('#mBoard .mt[data-i=\"0\"]').style.backgroundColor") != 'rgb(255, 201, 60)': falha(pg, f'{nome}: Enter não trocou a cor da placa')
                    await page.keyboard.press('ArrowRight')
                    if await page.evaluate("document.activeElement.dataset.i") != '1': falha(pg, f'{nome}: seta não andou pelo tabuleiro')
                    em_cima = await page.evaluate("""() => { const r = document.getElementById('espMM').getBoundingClientRect(); let n = 0; for (let x = r.left + 1; x < r.right; x += 6) for (let y = r.top + 1; y < r.bottom; y += 6) if (document.elementsFromPoint(x, y).some(e => e.closest('#mBoard .mbd') && !e.classList.contains('gnd') && !e.classList.contains('mbd'))) n++; return n; }""")
                    if em_cima: falha(pg, f'{nome}: o número da espessura ficou em cima do piso ({em_cima} pontos)')
                    href = await page.get_attribute('#mCalc', 'href')
                    if 'des=listras' not in href or 'esp=50' not in href or 'lay=' not in href: falha(pg, f'{nome}: link da calculadora sem o desenho ({href})')
                    if MODO == 'previa':
                        await page.click('#mGo'); await page.wait_for_timeout(200)
                        if not await page.evaluate("document.getElementById('pv').open") or (await page.text_content('#pvCode')) != 'LP-SIM': falha(pg, f'{nome}: janela de prévia não abriu')
                        await page.click('#pvClose')
                    # o desenho chega na calculadora
                    await page.goto(base + href + '&area=48'); await page.wait_for_timeout(500)
                    if (await page.text_content('#rDes')).strip() != 'Listras · Verde, Amarelo e Azul': falha('calculadora/', f'{nome}: desenho não chegou ({await page.text_content("#rDes")})')
                    if (await page.text_content('#rTotal')).strip() != '192 placas': falha('calculadora/', f'{nome}: conta errada ({await page.text_content("#rTotal")})')
                    if 'Quantidade estimada: 192 placas' not in await page.get_attribute('#enviar', 'data-t'): falha('calculadora/', f'{nome}: mensagem sem a quantidade')
                # ---- calculadora sozinha ----
                if pg == 'calculadora/':
                    await cabe(page, 'cBoard', pg, nome)
                    if (await page.text_content('#rDes')).strip() != 'A definir': falha(pg, f'{nome}: desenho devia começar "A definir"')
                    await page.fill('#larg', '6'); await page.fill('#comp', '8,5')
                    if (await page.text_content('#rTotal')).strip() != '204 placas': falha(pg, f'{nome}: 6 x 8,5 m devia dar 204 placas de 50 cm ({await page.text_content("#rTotal")})')
                    await page.click('#cUso [data-v=fit]')
                    if await page.is_visible('#alturaBox'): falha(pg, f'{nome}: altura do brinquedo aparece para academia')
                # ---- formulário do kit ----
                if pg == 'kit-condominio/':
                    if MODO == 'previa':
                        await page.click('#penviar')
                        if 'Preencha' not in await page.text_content('#pmsg'): falha(pg, f'{nome}: formulário vazio passou')
                        await page.fill('[name=nome]', 'Teste'); await page.fill('[name=empresa]', 'Construtora Teste'); await page.fill('[name=email]', 'teste@exemplo.com.br'); await page.fill('[name=cidade]', 'Guarulhos/SP')
                        await page.check('[name="areas[]"][value=Quadra]'); await page.click('#penviar'); await page.wait_for_timeout(200)
                        if 'Construtora Teste' not in await page.text_content('#pvMsg') or 'Quadra' not in await page.text_content('#pvMsg'): falha(pg, f'{nome}: prévia do formulário errada')
                    elif await page.is_visible('#proposta'): falha(pg, f'{nome}: formulário aparece sem FORM_URL')
                # ---- produção: nada de rastreador antes do Aceitar; depois, Contato em todo clique e Lead uma vez por visita ----
                if MODO == 'producao' and pg == '' and nome == 'computador':
                    c2 = await b.new_context(viewport=vp); await c2.route(lambda u: not u.startswith(base), lambda r: r.abort())
                    p2 = await c2.new_page(); fora = []
                    p2.on('request', lambda r: fora.append(r.url) if not r.url.startswith(base) else None)
                    await p2.goto(base, wait_until='load'); await p2.wait_for_timeout(400)
                    if fora: falha(pg, f'pedido a terceiros antes do Aceitar: {fora[:3]}')
                    if await p2.evaluate('!!window.fbq'): falha(pg, 'pixel existe antes do Aceitar')
                    await p2.click('#kfckSim'); await p2.wait_for_timeout(300)
                    if not any('connect.facebook.net' in u for u in fora): falha(pg, 'pixel não foi pedido depois do Aceitar')
                    await p2.evaluate("document.querySelectorAll('.js-orc').forEach(a => a.addEventListener('click', e => e.preventDefault()))")
                    await p2.click('.heroIn .js-orc'); await p2.click('.heroIn .js-orc')
                    evs = await p2.evaluate("window.fbq.queue.map(a => a[1])")
                    if evs.count('Contact') != 2 or evs.count('Lead') != 1 or 'Purchase' in evs: falha(pg, f'eventos do pixel errados: {evs}')
                    if not any('googletagmanager.com/gtag/js?id=AW-' in u for u in fora): falha(pg, 'tag do Google não foi pedida depois do Aceitar')
                    conv = await p2.evaluate("(window.dataLayer || []).map(a => Array.from(a)).filter(a => a[0] === 'event' && a[1] === 'conversion').map(a => a[2].send_to)")
                    if len(conv) != 2 or not all(re.match(r'^AW-\d+/[\w-]+$', c or '') for c in conv): falha(pg, f'conversão do Google Ads errada: {conv}')
                    await p2.close()
                    p3 = await c2.new_page(); fora3 = []   # visita seguinte: o Aceitar fica lembrado; e o Recusar também
                    p3.on('request', lambda r: fora3.append(r.url) if 'facebook' in r.url else None)
                    await p3.goto(base, wait_until='load'); await p3.wait_for_timeout(300)
                    if await p3.is_visible('#kfck') or not fora3: falha(pg, 'o Aceitar não ficou lembrado')
                    await c2.close()
                for e in erros: falha(pg, f'{nome}: erro no navegador: {e[:160]}')
                await page.close()
            await ctx.close()
        # ---- sem JavaScript: o conteúdo aparece e os botões de orçamento continuam funcionando ----
        sem = await b.new_context(viewport={'width': 390, 'height': 844}, java_script_enabled=False)
        for pg in ['', 'piso-para-escola/', 'kit-condominio/']:
            page = await sem.new_page(); await page.goto(base + pg, wait_until='load')
            invis = await page.locator('main h1, main h2, main p.lead').evaluate_all("els => els.filter(e => { const s = getComputedStyle(e); return s.visibility === 'hidden' || +s.opacity < 1; }).length")
            if invis: falha(pg, f'sem JavaScript: {invis} título(s) ou texto(s) invisíveis')
            hrefs = await page.locator('.js-orc').evaluate_all("els => els.map(a => a.getAttribute('href'))")
            if MODO == 'producao' and not all((h or '').startswith('/orcamento.php?o=LP-') for h in hrefs): falha(pg, 'sem JavaScript: botão de orçamento sem link do rodízio')
            await page.close()
        await sem.close()
        await b.close()
    srv.shutdown()
    print(f'\n{len(PAGINAS)} páginas x 2 telas ({MODO}):', 'TUDO CERTO' if not falhas else f'{len(falhas)} FALHA(S)')
    sys.exit(1 if falhas else 0)

asyncio.run(main())
