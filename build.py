#!/usr/bin/env python3
"""Kasfloor: gerador do site (páginas estáticas com endereço próprio).

  python3 build.py previa      -> grava as páginas na raiz deste repositório (GitHub Pages; botões só mostram a mensagem)
  python3 build.py producao    -> grava o pacote para subir no cPanel em ./_producao (botões abrem o rodízio)

Textos das páginas: dicionário SEG e funções pagina_*() abaixo. Configuração do site: CONFIG.
Fotos: colocar em src-img/ e rodar tools/images.py. Antes de publicar: python3 tests/smoke.py
"""
import html, json, os, shutil, sys
from urllib.parse import quote

MODO = sys.argv[1] if len(sys.argv) > 1 else 'previa'
PREVIA = MODO != 'producao'
RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = RAIZ if PREVIA else os.path.join(RAIZ, '_producao')
DOMINIO = 'https://kasfloor.com.br/'
VERSAO = 'v4 · 17/12'

CONFIG = {
    'PREVIA': PREVIA,                 # true = botões só mostram a mensagem; nada de pixel nem Google
    'PIXEL_ID': '938436880889147',    # Pixel da Meta da Kasfloor (só liga depois do "Aceitar")
    'GADS_ID': 'AW-331300873',        # Google Ads, conta 790-174-7421 (lido em 17/12 em Metas > Conversões). Vazio = desligado
    'GADS_LABEL': 'FQRyCKeohcwZEImA_Z0B',  # rótulo da conversão "Botão do WhatsApp (2)". Vazio = só carrega a tag
    'FORM_URL': '',                   # endereço do proposta.php (ex.: /proposta.php). Vazio = formulário escondido
}
for _k in ('GADS_ID', 'GADS_LABEL', 'FORM_URL'):   # dá para testar sem editar o arquivo: KF_FORM_URL=/proposta.php python3 build.py producao
    CONFIG[_k] = os.environ.get('KF_' + _k, CONFIG[_k])
CNPJ = ''   # razão social e CNPJ que vendem (Márcio confirma). Vazio = não aparece no rodapé

CFGTXT = '/* Kasfloor: configuração do site. Gerado pelo build.py (não editar aqui; editar CONFIG no build.py). */\nwindow.KF_CFG = ' + json.dumps(CONFIG, indent=2) + ';\n'
import hashlib as _h
CFGV = _h.sha256(CFGTXT.encode()).hexdigest()[:8]
MAN = json.load(open(os.path.join(RAIZ, 'img', 'manifest.json')))
INI = 'Olá! Vim pelo site da Kasfloor e quero '
esc = lambda s: html.escape(str(s), quote=True)


def ver(rel):
    """Sufixo ?v= com um código do conteúdo do arquivo: quando o arquivo muda, o navegador baixa de novo."""
    import hashlib
    return rel + '?v=' + hashlib.sha256(open(os.path.join(RAIZ, rel), 'rb').read()).hexdigest()[:8]


def img(R, nome, alt, sizes='100vw', lazy=True, cls=''):
    m = MAN[nome]; v = m['v']
    padrao = next((x for x in v if x[0] >= 800), v[-1])
    srcset = ', '.join(f'{R}img/{a} {w}w' for w, a in v)
    return (f'<img src="{R}img/{padrao[1]}" srcset="{srcset}" sizes="{sizes}" width="{m["w"]}" height="{m["h"]}" alt="{esc(alt)}"'
            + (' loading="lazy"' if lazy else ' fetchpriority="high"') + ' decoding="async"' + (f' class="{cls}"' if cls else '') + '>')


def orc(cod, msg, rotulo, cls='btn btn-acc', extra=''):
    """Botão de orçamento. Na produção já sai com o link do rodízio (funciona mesmo sem JavaScript)."""
    href = '#' if PREVIA else f'/orcamento.php?o={quote(cod)}&amp;t={quote(msg)}'
    return f'<a class="{cls} js-orc" data-o="{cod}" data-t="{esc(msg).replace(chr(10), "&#10;")}" href="{href}" rel="nofollow"{extra}>{rotulo}</a>'


NAV = [('kit-condominio/', 'Kit Condomínio'), ('piso-para-escola/', 'Escolas'), ('piso-para-condominio/', 'Condomínios'),
       ('piso-para-academia/', 'Academias'), ('piso-para-quadra/', 'Quadras'), ('normas/', 'Normas')]


def casca(R, slug, titulo, desc, corpo, scripts, ld=None, crumb=None):
    url = DOMINIO + slug
    nav = ''.join(f'<a href="{R}{h}"' + (' aria-current="page"' if h == slug else '') + f'>{t}</a>' for h, t in NAV)
    lds = [ld] if ld else []
    if crumb:
        lds.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': DOMINIO},
            {'@type': 'ListItem', 'position': 2, 'name': crumb, 'item': url}]})
    ldh = ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>\n' for x in lds)
    csp = ("default-src 'self'; script-src 'self' https://connect.facebook.net https://www.googletagmanager.com https://static.cloudflareinsights.com; "
           "style-src 'self' 'unsafe-inline'; font-src 'self'; "
           "img-src 'self' data: https://www.facebook.com https://www.google.com https://www.google.com.br https://googleads.g.doubleclick.net https://www.googletagmanager.com; "
           "frame-src https://www.google.com; "
           "connect-src 'self' https://www.facebook.com https://connect.facebook.net https://cloudflareinsights.com https://*.on.aws https://*.cloud.run https://www.google.com https://googleads.g.doubleclick.net https://www.googleadservices.com https://www.googletagmanager.com; "
           "object-src 'none'; base-uri 'self'; form-action 'self'")
    proto = (f'<div class="proto"><div class="wrap"><span class="tag">Prévia {VERSAO}</span><span>Não é o site no ar. Os botões mostram a mensagem que vai para o WhatsApp, sem abrir.</span></div></div>\n'
             if PREVIA else '')
    logo = MAN['logo']['v'][0][1]; logoc = MAN['logoclaro']['v'][0][1]
    js = ''.join(f'<script defer src="{R}{"js/config.js?v=" + CFGV if s == "config.js" else ver("js/" + s)}"></script>\n' for s in ['config.js', 'site.js'] + scripts)
    canon = '' if PREVIA else f'<link rel="canonical" href="{url}">\n'
    cnpj = f'<br><span class="cnpj">{esc(CNPJ)}</span>' if CNPJ else ''
    return f'''<!DOCTYPE html>
<html lang="pt-BR" data-root="{R}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(titulo)}{" (prévia)" if PREVIA else ""}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{"noindex,nofollow" if PREVIA else "index,follow"}">
{canon}<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#17191B">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Kasfloor">
<meta property="og:title" content="{esc(titulo)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMINIO}img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{R}favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="48x48" href="{R}favicon-48.png">
<link rel="apple-touch-icon" href="{R}apple-touch-icon.png">
<link rel="preload" href="{R}fonts/archivo-latin.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="{R}{ver("css/site.css")}">
{ldh}{js}</head>
<body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<div class="bar" id="bar"></div>
{proto}<header class="top">
  <div class="wrap">
    <a class="logo" href="{R if R else "./"}" aria-label="Kasfloor, página inicial"><img src="{R}img/{logo}" width="420" height="129" alt="Kasfloor. A natureza agradece."></a>
    <button class="burger" type="button" aria-label="Abrir menu" aria-expanded="false" aria-controls="nav" id="burger"><span></span><span></span><span></span></button>
    <nav class="nav" id="nav" aria-label="Navegação principal">
      {nav}
      <a class="btn btn-acc btn-sm" href="{R}calculadora/"{' aria-current="page"' if slug == 'calculadora/' else ''}>Calcular orçamento</a>
    </nav>
  </div>
</header>

<main id="conteudo">
{corpo}
</main>

<footer>
  <div class="wrap">
    <img src="{R}img/{logoc}" width="420" height="129" alt="Kasfloor" loading="lazy">
    <span>© Kasfloor · Rua Marinópolis, 648 – Guarulhos – SP{cnpj}</span>
    <div class="sp">
      <a href="https://www.instagram.com/kasfloor_ecopisos/" target="_blank" rel="noopener">Instagram</a>
      <a href="https://www.facebook.com/Kasfloor.com.br" target="_blank" rel="noopener">Facebook</a>
      <a href="https://www.tiktok.com/@kasfloor" target="_blank" rel="noopener">TikTok</a>
      <a href="https://www.youtube.com/channel/UCKuqsAz4WZ2JAsDCQA7Ky-Q" target="_blank" rel="noopener">YouTube</a>
      <a href="https://kasfloor.com.br/politica-de-privacidade/">Política de privacidade</a>
    </div>
  </div>
</footer>

<div id="kfck" role="dialog" aria-label="Aviso de cookies">Usamos cookies da Meta (Facebook e Instagram) e do Google para saber de onde vêm nossos clientes e melhorar os anúncios. <a href="https://kasfloor.com.br/politica-de-privacidade/">Política de privacidade</a><div class="bt"><button type="button" class="sim" id="kfckSim">Aceitar</button><button type="button" class="nao" id="kfckNao">Recusar</button></div></div>

<dialog id="pv" aria-labelledby="pvT"><div class="dlg">
  <span class="tag">Prévia</span>
  <h2 id="pvT" style="margin-top:14px;font-size:24px;font-weight:900">No site publicado, este botão abre o WhatsApp de vendas.</h2>
  <p style="margin-top:10px;color:var(--mut)">A mensagem já sai pronta e a origem fica registrada na planilha do rodízio com o código <code id="pvCode"></code></p>
  <pre id="pvMsg"></pre>
  <button class="btn" type="button" id="pvClose">Fechar</button>
</div></dialog>
</body>
</html>
'''


# ====================================================================== PÁGINA INICIAL
GERAL = 'Olá! Vim pelo site da Kasfloor e quero um orçamento.\nCidade: \nO que precisa: '
VERDE = ' style="background:var(--acc);border-color:var(--acc);color:#0E1A08"'


def fabrica(R):
    return f'''
  <section class="dark" id="fabrica">
    <div class="wrap fab">
      <div>
        <span class="eyebrow">Fábrica e vendas</span>
        <h2 class="h2">Venha conhecer a fábrica.</h2>
        <dl class="info">
          <div><dt>Endereço</dt><dd style="margin:0">Rua Marinópolis, 648 – Jardim Presidente Dutra, Guarulhos – SP</dd></div>
          <div><dt>Atendimento</dt><dd style="margin:0">Segunda a sexta, das 7h30 às 16h54.</dd></div>
          <div><dt>E-mail</dt><dd style="margin:0"><a href="mailto:kasfloor@kasfloor.com.br">kasfloor@kasfloor.com.br</a></dd></div>
        </dl>
        <div class="cta">
          {orc('LP-ONDE', GERAL, 'Falar com vendas', 'btn btn-acc', VERDE)}
          <a class="btn btn-line" href="https://www.google.com/maps/search/?api=1&amp;query=R.+Marin%C3%B3polis%2C+648%2C+Guarulhos+-+SP" target="_blank" rel="noopener">Ver como chegar <span class="arrow">→</span></a>
        </div>
      </div>
      <div class="map"><button type="button" class="mapbtn" id="mapBtn" data-title="Mapa: Kasfloor, Rua Marinópolis, 648, Guarulhos – SP" data-src="https://www.google.com/maps?q=R.+Marin%C3%B3polis,+648+-+Jardim+Presidente+Dutra,+Guarulhos+-+SP&amp;z=16&amp;output=embed"><span>Rua Marinópolis, 648<br>Guarulhos – SP</span><small>O mapa é do Google e só carrega quando você pedir.</small><i>Mostrar o mapa</i></button></div>
    </div>
  </section>
'''


def pagina_inicio():
    R = ''
    S4 = '(max-width:760px) 100vw, (max-width:1024px) 50vw, 33vw'
    K4 = '(max-width:1024px) 50vw, 25vw'
    caminhos = [
        ('piso-para-escola/', 'play2', 'Escolas e creches', 'Piso embaixo dos brinquedos e no pátio.', 'Ver piso para escola', ''),
        ('piso-para-condominio/', 'cond2', 'Condomínios', 'Parquinho, área de lazer e academia do prédio.', 'Ver piso para condomínio', ''),
        ('piso-para-academia/', 'acad2', 'Academias e boxes', 'Peso livre, box de crossfit e home gym.', 'Ver piso para academia', ''),
        ('piso-para-quadra/', 'quadra', 'Quadras esportivas', 'Piso modular de plástico, encaixe sem cola.', 'Ver piso para quadra', ''),
        ('revestimento-acustico/', 'rev-sala', 'Revestimento acústico', 'Placas de parede para salão, academia e escritório.', 'Ver revestimento', ''),
        ('anilhas-e-halteres/', 'anilha', 'Anilhas e halteres', 'Anilhas de borracha e torre de halteres.', 'Ver equipamentos', ' prod'),
    ]
    paths = '\n'.join(
        f'        <a class="path" href="{h}"><div class="ph{p}">{img(R, i, "", S4)}</div><div class="tx"><span class="n" aria-hidden="true">{n:02d}</span><h3>{t}</h3><p>{d}</p><span class="go">{g} <span class="arrow">→</span></span></div></a>'
        for n, (h, i, t, d, g, p) in enumerate(caminhos, 1))
    corpo = f'''
  <!-- cena A: a placa do topo vira um piso inteiro conforme a rolagem -->
  <section class="sceneA" id="sceneA">
    <div class="stage">
      <div class="glow"></div>
      <div class="heroTxt"><div class="wrap"><div class="heroIn" id="heroIn">
        <span class="eyebrow">Fábrica em Guarulhos – SP</span>
        <h1 id="h1">Piso de borracha para <em>parquinho, condomínio e academia.</em></h1>
        <p class="lead">Placas de 10 a 50 mm que amortecem os impactos, feitas com borracha reciclada de pneu. Monte o desenho, veja quantas placas precisa e receba o orçamento pelo WhatsApp.</p>
        <div class="cta">
          <a class="btn btn-acc" href="calculadora/">Calcular meu orçamento <span class="arrow">→</span></a>
          {orc('LP-HERO', GERAL, 'Falar com um vendedor', 'btn btn-line')}
        </div>
      </div></div></div>
      <div class="world" aria-hidden="true"><div class="floor" id="floor"><div class="base" id="base"></div></div></div>
      <div class="capA" id="capA" aria-hidden="true"><div class="wrap"><b id="capN">1 placa</b><span id="capM">0,25 m²</span></div></div>
      <div class="endA" id="endA"><div class="wrap"><p class="h2">Seu piso, placa por placa.</p><a class="btn btn-acc" href="#monte">Montar o meu piso <span class="arrow">→</span></a></div></div>
      <div class="hintA" id="hintA" aria-hidden="true">Role para montar o piso</div>
    </div>
  </section>

  <section class="factsec">
    <div class="wrap"><div class="facts">
      <div><b>10 a 50 mm</b><span>de espessura</span></div>
      <div><b>50 × 50 e 100 × 100</b><span>placas em cm</span></div>
      <div><b>Pneu reciclado</b><span>matéria-prima dos pisos</span></div>
      <div><b><span id="cnt">22</span> mil</b><span>seguidores no Instagram</span></div>
    </div></div>
  </section>

  <section id="produtos">
    <div class="wrap">
      <div class="head">
        <div><span class="eyebrow">Para quem é</span><h2 class="h2">Onde o piso vai ser instalado?</h2></div>
        <p class="lead" style="margin:0">Cada caminho mostra o produto indicado, as dúvidas mais comuns e o orçamento daquele tipo de obra.</p>
      </div>
      <div class="paths">
{paths}
      </div>
    </div>
  </section>

  <section class="dark kitsec" id="kit">
    <div class="wrap">
      <div class="head">
        <div><span class="eyebrow">Kit Condomínio · para construtoras</span><h2 class="h2">As áreas de lazer do condomínio com um fornecedor só.</h2></div>
        <p class="lead" style="margin:0">Um pedido, um contato e uma entrega, direto da fábrica. Escolha só as áreas da sua obra. Atendemos todo o Brasil.</p>
      </div>
      <div class="kitg">
        <figure>{img(R, 'kit-play', 'Playground de condomínio com piso de borracha colorido', K4)}<figcaption><b>Playground</b>Pisos da linha Play</figcaption></figure>
        <figure>{img(R, 'quadra', 'Quadra com piso modular amarelo e azul', K4)}<figcaption><b>Quadra</b>Piso modular de plástico virgem</figcaption></figure>
        <figure>{img(R, 'torre', 'Torre de halteres em academia', K4)}<figcaption><b>Academia</b>Piso, anilhas e torre de halteres</figcaption></figure>
        <figure>{img(R, 'rev-sala', 'Sala com revestimento acústico de parede (imagem ilustrativa)', K4)}<figcaption><b>Salão de festas</b>Revestimento acústico de parede · imagem ilustrativa</figcaption></figure>
      </div>
      <div class="cta">
        {orc('LP-KIT', SEG['kit-condominio/']['t'], 'Orçar o Kit Condomínio', 'btn btn-acc', VERDE)}
        <a class="btn btn-line" href="kit-condominio/">Ver o que vem no kit <span class="arrow">→</span></a>
      </div>
    </div>
  </section>

  <!-- cena B: o pneu se desfaz em grânulos e vira placa -->
  <section class="sceneB paper" id="sceneB">
    <div class="stage"><div class="wrap gridB">
      <div>
        <span class="eyebrow">Do pneu ao piso</span>
        <h2 class="h2">O pneu usado vira a placa do seu piso.</h2>
        <ol class="stepsB" id="stepsB" data-n="1 / 3">
          <li class="on"><b>01</b><div><h3>Pneu usado</h3><p>A matéria-prima é a borracha de pneu que saiu de uso.</p></div></li>
          <li><b>02</b><div><h3>Borracha triturada</h3><p>O pneu é triturado até virar grânulos de borracha.</p></div></li>
          <li><b>03</b><div><h3>Placa prensada</h3><p>Os grânulos são prensados em placas e peças de encaixe de 10 a 50 mm.</p></div></li>
        </ol>
      </div>
      <canvas id="cvB" aria-hidden="true"></canvas>
    </div></div>
  </section>

  <section id="monte">
    <div class="wrap mont">
      <div class="mctl">
        <span class="eyebrow">Monte seu piso</span>
        <h2 class="h2">Desenho, cores e espessura.</h2>
        <p class="lead">Escolha e veja o piso pronto. Gire o piso e toque numa placa para trocar só ela. No parquinho, a espessura depende da altura do brinquedo mais alto.</p>
        <div class="g"><h3>Desenho</h3><div class="chips" id="mPat" role="group" aria-label="Desenho do piso"></div></div>
        <div class="g gc"><div><h3>Cor 1</h3><div class="sws" id="mC1" role="group" aria-label="Cor 1"></div></div><div><h3>Cor 2</h3><div class="sws" id="mC2" role="group" aria-label="Cor 2"></div></div><div><h3>Cor 3 <small>(opcional)</small></h3><div class="sws" id="mC3" role="group" aria-label="Cor 3, opcional"></div></div></div>
        <div class="g"><h3 id="espL">Espessura</h3><div class="slide"><input type="range" id="espR" min="0" max="6" step="1" value="3" aria-labelledby="espL" aria-valuetext="25 milímetros"><div class="ticks" id="espT" aria-hidden="true"></div></div></div>
        <div class="g"><h3>Placa</h3><div class="chips" id="mPlaca" role="group" aria-label="Tamanho da placa"><button class="chip" type="button" data-v="0.25" aria-pressed="true">50 × 50 cm</button><button class="chip" type="button" data-v="1" aria-pressed="false">100 × 100 cm</button></div></div>
        <div class="cta">{orc('LP-SIM', INI + 'um orçamento.', 'Orçar este piso <span class="arrow">→</span>', 'btn btn-acc', ' id="mGo"')}<a class="btn btn-line" id="mCalc" href="calculadora/">Calcular a quantidade</a></div>
      </div>
      <div class="mview">
        <div class="mboard" id="mBoard"></div>
        <p class="mm"><span id="espMM">25</span><small>mm</small><em id="mDesc">Xadrez · Verde e Amarelo</em><em class="sm">Espessura ampliada para ver melhor · cores de referência</em></p>
      </div>
    </div>
  </section>

  <section class="dark" id="orcamento">
    <div class="wrap quick">
      <div>
        <span class="eyebrow">Orçamento sem espera</span>
        <h2 class="h2">Quantos metros tem a sua área?</h2>
        <p class="lead">A calculadora mostra a quantidade de placas e monta o pedido. O vendedor só confirma preço, frete e prazo.</p>
      </div>
      <div>
        <form id="quick" action="calculadora/" novalidate>
          <input id="quickArea" name="area" inputmode="decimal" placeholder="Ex.: 48 m²" aria-label="Área em metros quadrados">
          <button type="submit">Calcular <span class="arrow">→</span></button>
        </form>
        <small>Não sabe a área? Na calculadora dá para informar largura e comprimento.</small>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap safe">
      <div>
        <span class="eyebrow">Segurança e normas</span>
        <h2 class="h2">O documento que o seu projeto exige.</h2>
        <p class="lead">Escola, condomínio e prefeitura pedem laudo antes de comprar. A ficha técnica e a cópia do laudo seguem junto com o orçamento.</p>
        <div class="cta"><a class="btn btn-line" href="normas/">Ver segurança e normas <span class="arrow">→</span></a></div>
      </div>
      <div>
        <div class="docs">
          <div class="doc"><span class="n" aria-hidden="true">01</span><div><h3>Laudo de altura de queda</h3><p>Piso ensaiado em laboratório conforme a ABNT NBR 16071-3.</p></div></div>
          <div class="doc"><span class="n" aria-hidden="true">02</span><div><h3>Ficha técnica</h3><p>Medidas, espessuras, peso e composição de cada placa.</p></div></div>
          <div class="doc"><span class="n" aria-hidden="true">03</span><div><h3>Proposta por escrito</h3><p>Quantidade de placas, frete e prazo, para levar à assembleia ou anexar ao projeto.</p></div></div>
        </div>
      </div>
    </div>
  </section>

  <section class="dark" id="obras">
    <div class="wrap">
      <div class="head">
        <div><span class="eyebrow">Obras entregues</span><h2 class="h2">Parquinhos, academias e áreas de lazer com piso Kasfloor.</h2></div>
        <a class="btn btn-line" href="https://www.instagram.com/kasfloor_ecopisos/" target="_blank" rel="noopener">Mais obras no Instagram <span class="arrow">→</span></a>
      </div>
      <div class="works" id="works">
        <figure>{img(R, 'kit-play', 'Parquinho de condomínio com piso de borracha colorido', K4)}</figure>
        <figure>{img(R, 'play', 'Parquinho com piso de borracha verde', K4)}</figure>
        <figure>{img(R, 'acad2', 'Academia com piso de borracha preto', K4)}</figure>
        <figure>{img(R, 'conv', 'Varanda com piso de borracha sextavado', K4)}</figure>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="head"><div><span class="eyebrow">Como funciona</span><h2 class="h2">Do cálculo ao pedido, sem cadastro.</h2></div></div>
      <div class="steps">
        <div class="step"><span class="n" aria-hidden="true">01</span><h3>Você calcula</h3><p>Área, tamanho da placa e espessura. A quantidade sai na hora.</p></div>
        <div class="step"><span class="n" aria-hidden="true">02</span><h3>Envia o pedido</h3><p>A mensagem vai pronta para o WhatsApp de vendas, com tudo o que você escolheu.</p></div>
        <div class="step"><span class="n" aria-hidden="true">03</span><h3>Recebe a proposta</h3><p>Um vendedor da fábrica confirma preço, frete e prazo.</p></div>
      </div>
    </div>
  </section>
{fabrica(R)}'''
    ld = {'@context': 'https://schema.org', '@type': 'LocalBusiness', 'name': 'Kasfloor', 'url': DOMINIO,
          'image': DOMINIO + 'img/og.jpg', 'logo': DOMINIO + 'img/' + MAN['logo']['v'][0][1], 'email': 'kasfloor@kasfloor.com.br',
          'description': 'Fábrica de pisos de borracha reciclada para parquinho, escola, condomínio e academia.',
          'address': {'@type': 'PostalAddress', 'streetAddress': 'Rua Marinópolis, 648', 'addressLocality': 'Guarulhos',
                      'addressRegion': 'SP', 'postalCode': '07172-100', 'addressCountry': 'BR'},
          'openingHours': 'Mo-Fr 07:30-16:54', 'areaServed': 'BR',
          'sameAs': ['https://www.instagram.com/kasfloor_ecopisos/', 'https://www.facebook.com/Kasfloor.com.br',
                     'https://www.tiktok.com/@kasfloor', 'https://www.youtube.com/channel/UCKuqsAz4WZ2JAsDCQA7Ky-Q']}
    return casca(R, '', 'Kasfloor | Pisos de borracha para parquinho, condomínio e academia, direto da fábrica',
                 'Fábrica de pisos de borracha em Guarulhos/SP. Placas de 10 a 50 mm para parquinho, escola, condomínio e academia. Monte o desenho, calcule a quantidade e peça o orçamento pelo WhatsApp.',
                 corpo, ['sim.js', 'home.js'], ld)


# ====================================================================== PÁGINAS DE LINHA
SEG = {
    'piso-para-escola/': dict(n='Escolas e creches', img='play2', o='LP-PLAY', calc='play',
        titulo='Piso de borracha para parquinho de escola e creche | Kasfloor',
        desc='Piso de borracha para o parquinho e o pátio da escola. Placas e peças de encaixe de 10 a 50 mm, nas cores da escola. Fábrica em Guarulhos/SP. Peça o orçamento.',
        h='Piso de borracha para o parquinho da escola.',
        p='Placas e peças de encaixe que amortecem os impactos embaixo dos brinquedos. A escola escolhe as cores e a espessura indicada para a altura de cada brinquedo.',
        l=[('Espessura', '10 a 50 mm'), ('Cores', 'Verde, verde-claro, amarelo, azul, vermelho e preto'), ('Onde usar', 'Embaixo dos brinquedos, no pátio e na área de recreação'), ('Documentos', '<a href="../normas/">Laudo NBR 16071-3</a> e ficha técnica, enviados com o orçamento')],
        t=INI + 'orçamento de piso para parquinho.\nCidade: \nÁrea aproximada (m²): ',
        f=[('Qual espessura a escola precisa?', 'Depende da altura do brinquedo mais alto. Informe a altura na calculadora e o vendedor indica a espessura.'), ('Dá para montar um desenho com as cores da escola?', 'Sim. Na calculadora você monta o desenho e ele segue junto no pedido.'), ('A escola recebe documento do piso?', 'Sim. Junto com o orçamento seguem a ficha técnica e a cópia do laudo de impacto.')],
        alt='Crianças brincando em parquinho de escola com piso de borracha colorido'),
    'piso-para-condominio/': dict(n='Condomínios', img='cond2', o='LP-COND', calc='cond',
        titulo='Piso de borracha para condomínio: parquinho e academia | Kasfloor',
        desc='Piso de borracha para o parquinho, a área de lazer e a academia do condomínio. Proposta por escrito para a assembleia. Fábrica em Guarulhos/SP, atendimento em todo o Brasil.',
        h='Piso de borracha para o parquinho e a academia do condomínio.',
        p='O mesmo fornecedor atende a área das crianças e a sala de ginástica. O síndico recebe a proposta por escrito para levar à assembleia.',
        l=[('Espessura', '10 a 50 mm'), ('Placas', '50 × 50 e 100 × 100 cm'), ('Onde usar', 'Parquinho, área de lazer e academia do prédio'), ('Obra nova', '<a href="../kit-condominio/">Kit Condomínio</a>: playground, quadra, academia e salão no mesmo pedido'), ('Proposta', 'Por escrito, com quantidade de placas, frete e prazo')],
        t=INI + 'orçamento de piso para condomínio.\nCidade: \nÁrea aproximada (m²): ',
        f=[('Preciso medir a área antes?', 'Largura e comprimento bastam. A calculadora faz a conta e mostra a quantidade de placas.'), ('O piso serve para parquinho e academia?', 'Sim. Muda a espessura e o tamanho da placa de cada ambiente.'), ('O piso ajuda com o barulho da academia?', 'O piso de borracha reduz o barulho do impacto dos pesos no chão. O vendedor indica a espessura para o seu caso.'), ('Como apresento para a assembleia?', 'O vendedor envia a proposta por escrito pelo WhatsApp ou por e-mail.')],
        alt='Parquinho de condomínio com piso de borracha em cores'),
    'piso-para-academia/': dict(n='Academias e boxes', img='acad2', o='LP-FIT', calc='fit',
        titulo='Piso de borracha para academia, box e home gym | Kasfloor',
        desc='Piso de borracha para a área de peso livre, box de crossfit e home gym. Placas de 50 × 50 e 100 × 100 cm, de 10 a 50 mm, direto da fábrica em Guarulhos/SP.',
        h='Piso de borracha para peso livre, box e home gym.',
        p='Placas para a área de peso livre, o box de crossfit e a sala de treino em casa, direto da fábrica.',
        l=[('Placas', '50 × 50 e 100 × 100 cm'), ('Espessura', '10 a 50 mm'), ('Onde usar', 'Peso livre, box de crossfit, estúdio e home gym'), ('Equipamentos', '<a href="../anilhas-e-halteres/">Anilhas, halteres sextavados e torre</a> no mesmo pedido')],
        t=INI + 'orçamento de piso para academia.\nCidade: \nÁrea aproximada (m²): ',
        f=[('Qual placa usar na área de peso livre?', 'Informe a área e o uso na calculadora. O vendedor indica a espessura para o peso que cai no chão.'), ('Vocês vendem para home gym?', 'Sim. Informe a área na calculadora e o vendedor confirma o pedido.'), ('Posso pedir anilhas no mesmo orçamento?', 'Sim. Anilhas, halteres e a torre vão no mesmo pedido.')],
        alt='Academia com piso de borracha preto na área de musculação'),
    'piso-para-quadra/': dict(n='Quadras esportivas', img='quadra', o='LP-QUADRA', calc='',
        titulo='Piso modular para quadra esportiva | Kasfloor',
        desc='Piso modular de plástico virgem para quadra: placas de 25, 29 e 33 cm, 11 a 12 mm, encaixe sem cola. Para futsal, basquete, vôlei e handebol. Atendemos todo o Brasil.',
        h='Piso modular para quadra esportiva.',
        p='Placas de plástico virgem que se encaixam sem cola: dá para montar, desmontar e trocar só uma placa. Para futsal, basquete, vôlei e handebol.',
        l=[('Material', 'Plástico virgem'), ('Placas', '25 × 25, 29 × 29 e 33 × 33 cm'), ('Espessura', '11 a 12 mm'), ('Instalação', 'Encaixe sem cola, sobre base firme e nivelada')],
        t=INI + 'orçamento de piso modular para quadra.\nCidade: \nMedidas da quadra (m): ',
        f=[('Precisa de cola?', 'Não. As placas se encaixam e podem ser desmontadas e levadas para outro lugar.'), ('Qual base a quadra precisa?', 'Uma base firme e nivelada, como um contrapiso de concreto.'), ('Quais cores existem?', 'Pergunte ao vendedor as cores disponíveis no momento do pedido.')],
        alt='Quadra externa com piso modular amarelo e azul'),
    'revestimento-acustico/': dict(n='Revestimento acústico', img='rev-sala', o='LP-REV', calc='',
        titulo='Revestimento acústico de parede em borracha | Kasfloor',
        desc='Revestimento acústico de parede em placas de borracha de 50 × 50 cm, 8 mm, em vários desenhos. Para salão de festas, academia e escritório. Direto da fábrica.',
        h='Revestimento acústico de parede.',
        p='Placas de borracha para parede, em vários desenhos, para salão de festas, academia, escritório e outros ambientes internos.',
        l=[('Placa', '50 × 50 cm, 8 mm'), ('Rendimento', '4 placas por m²'), ('Desenhos', 'Labirinto, Vortex, Vetor, Zorro, Abstrato, Onda, Ripado, Canjica, Rampa, Tsunami, Pitágoras, Tijolo e Tijolinho'), ('Sextavados', 'Seta, Anglo e 3D, 21 peças por m²')],
        t=INI + 'orçamento de revestimento acústico.\nCidade: \nÁrea da parede (m²): \nDesenho: ',
        f=[('Quantas placas vão por m²?', 'Nas placas de 50 × 50 cm, 4 por m². Nos sextavados, 21 peças por m².'), ('As imagens são de obra pronta?', 'As imagens desta página são ilustrativas. Peça ao vendedor fotos do desenho que você escolheu.')],
        mod=[('rev-onda', 'Onda'), ('rev-vetor', 'Vetor'), ('rev-labirinto', 'Labirinto'), ('rev-zorro', 'Zorro')],
        alt='Sala com revestimento acústico de parede em placas de borracha (imagem ilustrativa)'),
    'anilhas-e-halteres/': dict(n='Anilhas e halteres', img='torre', o='LP-EQUIP', calc='',
        titulo='Anilhas de borracha e torre de halteres | Kasfloor',
        desc='Anilhas de borracha, halteres sextavados de 1 a 10 kg e torre de halteres completa, no mesmo pedido do piso da academia. Direto da fábrica em Guarulhos/SP.',
        h='Anilhas, halteres e torre para a sua academia.',
        p='Anilhas de borracha, halteres sextavados e a torre para organizar a sala de treino, no mesmo pedido do piso.',
        l=[('Anilhas', 'De borracha'), ('Halteres', 'Sextavados, de 1 a 10 kg'), ('Torre de halteres', 'Completa, com os pares de 1 a 10 kg'), ('Pedido', 'Informe peso e quantidade de cada item')],
        t=INI + 'orçamento de anilhas, halteres ou torre.\nCidade: \nO que precisa (peso e quantidade): ',
        f=[('Como informo o que preciso?', 'Liste o peso e a quantidade de cada item na mensagem. O vendedor responde com preço e prazo.'), ('Posso comprar junto com o piso?', 'Sim. Vai tudo no mesmo pedido.')],
        alt='Torre de halteres sextavados em academia'),
    'kit-condominio/': dict(n='Kit Condomínio', img='kit-play', o='LP-KIT', calc='cond', form=True,
        titulo='Kit Condomínio para construtoras: playground, quadra, academia e salão | Kasfloor',
        desc='Kit Condomínio Kasfloor para construtoras: piso do playground, da quadra e da academia, anilhas, halteres e revestimento acústico do salão. Um fornecedor, direto da fábrica, para todo o Brasil.',
        h='As áreas de lazer do condomínio com um fornecedor só.',
        p='Para construtoras e condomínios: piso do playground, da quadra e da academia, anilhas e halteres, e revestimento acústico para o salão de festas. Um pedido, um contato e uma entrega, direto da fábrica. Atendemos todo o Brasil.',
        l=[('Playground', '<a href="../piso-para-escola/">Pisos da linha Play</a>, em placas e peças de encaixe'), ('Quadra', '<a href="../piso-para-quadra/">Piso modular</a> de plástico virgem, encaixe sem cola'), ('Academia', '<a href="../piso-para-academia/">Piso de academia</a>, anilhas de borracha e <a href="../anilhas-e-halteres/">torre de halteres</a> de 1 a 10 kg'), ('Salão de festas', '<a href="../revestimento-acustico/">Revestimento acústico</a> de parede'), ('Atendimento', 'Todo o Brasil')],
        t=INI + 'orçamento do Kit Condomínio.\nEmpreendimento: \nCidade: \nÁreas: playground / quadra / academia / salão\nPrevisão da obra: ',
        f=[('Preciso comprar o kit inteiro?', 'Não. Escolha só as áreas da sua obra. O vendedor monta a proposta com o que você precisa.'), ('Vocês atendem fora de São Paulo?', 'Sim, atendemos todo o Brasil. Frete e prazo seguem na proposta.'), ('A proposta sai por escrito?', 'Sim. O vendedor envia a proposta por escrito pelo WhatsApp ou por e-mail.')],
        alt='Playground de condomínio com piso de borracha colorido'),
}
ORDEM = ['kit-condominio/', 'piso-para-escola/', 'piso-para-condominio/', 'piso-para-academia/', 'piso-para-quadra/', 'revestimento-acustico/', 'anilhas-e-halteres/']
CURTO = {'kit-condominio/': 'Playground, quadra, academia e salão no mesmo pedido.', 'piso-para-escola/': 'Parquinho e pátio.',
         'piso-para-condominio/': 'Parquinho e academia do prédio.', 'piso-para-academia/': 'Peso livre, box e home gym.',
         'piso-para-quadra/': 'Piso modular de plástico.', 'revestimento-acustico/': 'Placas de borracha para parede.',
         'anilhas-e-halteres/': 'Anilhas e torre de halteres.'}


def formulario():
    return f'''
  <section class="dark" id="proposta">
    <div class="wrap">
      <span class="eyebrow">Para construtoras</span>
      <h2 class="h2">Prefere receber a proposta por e-mail?</h2>
      <p class="lead">Informe os dados da obra. Um vendedor responde com a proposta por escrito.</p>
      <form class="pform" id="pform" novalidate>
        <label>Nome<input name="nome" autocomplete="name" maxlength="80" required></label>
        <label>Empresa<input name="empresa" autocomplete="organization" maxlength="100" required></label>
        <label>E-mail<input name="email" type="email" autocomplete="email" maxlength="100" required></label>
        <label><span>Telefone <small>(opcional)</small></span><input name="telefone" type="tel" autocomplete="tel" maxlength="20"></label>
        <label>Cidade e estado da obra<input name="cidade" maxlength="80" required></label>
        <label><span>Previsão da obra <small>(opcional)</small></span><input name="previsao" maxlength="60"></label>
        <fieldset class="full"><legend>Áreas</legend><div class="cks">
          <label><input type="checkbox" name="areas[]" value="Playground">Playground</label>
          <label><input type="checkbox" name="areas[]" value="Quadra">Quadra</label>
          <label><input type="checkbox" name="areas[]" value="Academia">Academia</label>
          <label><input type="checkbox" name="areas[]" value="Salão de festas">Salão de festas</label>
        </div></fieldset>
        <label class="full"><span>Mensagem <small>(opcional)</small></span><textarea name="mensagem" maxlength="1500"></textarea></label>
        <div class="hp" aria-hidden="true"><label>Não preencha este campo<input name="site" tabindex="-1" autocomplete="off"></label></div>
        <div class="full"><button class="btn btn-acc" type="submit" id="penviar"{VERDE}>Pedir proposta por e-mail</button></div>
        <p class="full msg" id="pmsg" role="status" aria-live="polite"></p>
        <small class="full">Usamos estes dados só para responder ao seu pedido. <a href="https://kasfloor.com.br/politica-de-privacidade/">Política de privacidade</a></small>
      </form>
    </div>
  </section>'''


def pagina_seg(slug):
    s = SEG[slug]; R = '../'
    lista = ''.join(f'<li><b>{esc(a)}</b><span>{b}</span></li>' for a, b in s['l'])
    faq = ''.join(f'<details><summary>{esc(a)}</summary><p>{esc(b)}</p></details>' for a, b in s['f'])
    mod = ''
    if s.get('mod'):
        mod = ('<div class="models">' + ''.join(f'<figure>{img(R, i, "Revestimento modelo " + t + " (imagem ilustrativa)", "(max-width:760px) 45vw, 12vw")}<figcaption>{t}</figcaption></figure>' for i, t in s['mod'])
               + '</div><p class="hint">Imagens ilustrativas dos modelos.</p>')
    calc = f'<a class="btn btn-acc" href="{R}calculadora/?uso={s["calc"]}">Calcular orçamento <span class="arrow">→</span></a>' if s['calc'] else ''
    outras = ''.join(f'<a href="{R}{k}">{SEG[k]["n"]}<span>{CURTO[k]}</span></a>' for k in ORDEM if k != slug)
    corpo = f'''
  <section class="seg"><div class="wrap"><div>
      <p class="crumb"><a href="{R}">Início</a> / {esc(s["n"])}</p>
      <span class="eyebrow">{esc(s["n"])}</span>
      <h1 style="margin-top:18px">{esc(s["h"])}</h1>
      <p class="lead">{esc(s["p"])}</p>
      <div class="cta">{calc}{orc(s["o"], s["t"], "Orçar no WhatsApp", "btn " + ("btn-line" if s["calc"] else "btn-acc"))}</div>
      <ul class="list">{lista}</ul>
      {mod}
      <div class="faq"><h2 style="font-size:22px;font-weight:900;margin-bottom:8px">Dúvidas comuns</h2>{faq}</div>
    </div><div class="ph">{img(R, s["img"], s["alt"], "(max-width:1024px) 100vw, 45vw", lazy=False)}</div></div>
  </section>
{formulario() if s.get("form") else ""}
  <section class="paper" style="padding:72px 0">
    <div class="wrap">
      <div class="head" style="margin-bottom:30px"><div><span class="eyebrow">Outras linhas</span><h2 class="h2" style="font-size:clamp(28px,3vw,40px)">Tudo da mesma fábrica.</h2></div></div>
      <nav class="rel" aria-label="Outras linhas">{outras}</nav>
    </div>
  </section>'''
    return casca(R, slug, s['titulo'], s['desc'], corpo, [], crumb=s['n'])


# ====================================================================== NORMAS
def pagina_normas():
    R = '../'
    pro = INI + 'ficha técnica e orçamento para especificar o piso.\nCidade: \nÁrea aproximada (m²): '
    h2 = 'style="font-size:19px;font-weight:800"'
    corpo = f'''
  <section class="seg" style="padding-bottom:40px">
    <div class="wrap" style="display:block">
      <p class="crumb"><a href="{R}">Início</a> / Segurança e normas</p>
      <span class="eyebrow">Segurança e normas</span>
      <h1 style="margin-top:18px;max-width:18ch">Laudos e documentos do piso Kasfloor.</h1>
      <p class="lead">O piso de borracha amortece o impacto embaixo dos brinquedos. Esta página reúne os documentos do piso de playground.</p>
    </div>
  </section>
  <section style="padding-top:20px">
    <div class="wrap safe">
      <div>
        <div class="docs">
          <div class="doc"><span class="n" aria-hidden="true">01</span><div><h2 {h2}>Laudo de altura crítica de queda (NBR 16071-3)</h2><p style="margin-top:10px">Ensaio de absorção de impacto conforme a ABNT NBR 16071-3:2021, feito pelo Lab System (relatório nº 1420821, agosto de 2021). A placa de 15 mm ficou dentro do limite da norma para queda livre de até 0,7 m. Um segundo ensaio, de outubro de 2021, com placa de 1,00 × 1,00 m, ficou dentro do limite até 1,7 m. Peça a cópia do laudo ao vendedor.</p></div></div>
          <div class="doc"><span class="n" aria-hidden="true">02</span><div><h2 {h2}>Qual espessura usar?</h2><p style="margin-top:10px">Depende da altura do brinquedo mais alto e do local. Informe a altura na <a href="{R}calculadora/">calculadora</a> ou no WhatsApp: o vendedor indica a espessura e envia a ficha técnica junto com o orçamento.</p></div></div>
          <div class="doc"><span class="n" aria-hidden="true">03</span><div><h2 {h2}>Ficha técnica das placas</h2><p style="margin-top:10px">Placas de 50 × 50 cm e de 1,00 × 1,00 m, de 15 a 50 mm. Granulado de pneu reciclado (borracha SBR) com resina de poliuretano e pigmento, prensado em fábrica. A placa de 1,00 × 1,00 m pesa de 14 kg (15 mm) a 43 kg (50 mm). Tolerância de ±5 mm. Também em peças de encaixe: ossinho, wave, street e romano.</p></div></div>
        </div>
      </div>
      <div>
        <h2 style="font-size:26px;font-weight:900">Vai especificar o piso em projeto ou licitação?</h2>
        <p class="lead">Arquitetos, engenheiros e compradores públicos recebem a ficha técnica e o orçamento para anexar ao processo.</p>
        <div class="cta">{orc('LP-PRO', pro, 'Pedir ficha técnica')}</div>
      </div>
    </div>
  </section>'''
    return casca(R, 'normas/', 'Segurança e normas: laudo NBR 16071-3 e ficha técnica do piso | Kasfloor',
                 'Laudo de absorção de impacto conforme a ABNT NBR 16071-3 e ficha técnica das placas de piso de borracha Kasfloor para playground. Peça a cópia junto com o orçamento.',
                 corpo, [], crumb='Segurança e normas')


# ====================================================================== CALCULADORA
def pagina_calc():
    R = '../'
    h2 = ''
    corpo = f'''
  <section class="seg" style="padding-bottom:30px">
    <div class="wrap" style="display:block">
      <p class="crumb"><a href="{R}">Início</a> / Calculadora</p>
      <span class="eyebrow">Calculadora</span>
      <h1 style="margin-top:18px;max-width:16ch">Monte o seu orçamento.</h1>
      <p class="lead">Quatro escolhas e o pedido sai pronto. Nada fica salvo nesta página.</p>
    </div>
  </section>
  <section style="padding-top:10px">
    <div class="wrap calc">
      <div>
        <div class="blk"><h2 {h2}><i>01</i> Onde vai o piso?</h2>
          <div class="chips" id="cUso" role="group" aria-label="Onde vai o piso">
            <button class="chip" type="button" data-v="play" aria-pressed="true">Parquinho ou escola</button>
            <button class="chip" type="button" data-v="cond" aria-pressed="false">Condomínio</button>
            <button class="chip" type="button" data-v="fit" aria-pressed="false">Academia</button>
          </div>
        </div>
        <div class="blk"><h2 {h2}><i>02</i> Qual é a área?</h2>
          <div class="row">
            <label class="fld">Área (m²)<input id="area" inputmode="decimal" placeholder="48"></label>
            <span class="or">ou</span>
            <label class="fld">Largura (m)<input id="larg" inputmode="decimal" placeholder="6"></label>
            <label class="fld">Comprimento (m)<input id="comp" inputmode="decimal" placeholder="8"></label>
          </div>
        </div>
        <div class="blk"><h2 {h2}><i>03</i> Placa e espessura</h2>
          <div class="chips" id="cPlaca" role="group" aria-label="Tamanho da placa">
            <button class="chip" type="button" data-v="0.25" aria-pressed="true">50 × 50 cm</button>
            <button class="chip" type="button" data-v="1" aria-pressed="false">100 × 100 cm</button>
          </div>
          <div class="chips" id="cEsp" role="group" aria-label="Espessura"></div>
          <div id="alturaBox">
            <p class="hint">Para parquinho, a espessura depende da altura do brinquedo mais alto.</p>
            <label class="fld" style="margin-top:12px">Brinquedo mais alto
              <select id="altura" style="width:240px"><option value="">Não sei informar</option><option>até 1 m</option><option>de 1 a 1,5 m</option><option>de 1,5 a 2 m</option><option>acima de 2 m</option></select>
            </label>
            <p class="hint" style="margin-top:14px">Com a altura do brinquedo, o vendedor indica a espessura certa.</p>
          </div>
        </div>
        <div class="blk mctl2"><h2 {h2}><i>04</i> Desenho e cores <span style="font:600 14px/1 var(--fb);color:var(--mut)">(opcional)</span></h2>
          <div class="mview"><div class="mboard" id="cBoard"></div></div>
          <div class="g"><h3 class="lb">Desenho</h3><div class="chips" id="cPat" role="group" aria-label="Desenho do piso" style="margin-top:0"></div></div>
          <div class="g gc"><div><h3 class="lb">Cor 1</h3><div class="sws" id="cC1" role="group" aria-label="Cor 1"></div></div><div><h3 class="lb">Cor 2</h3><div class="sws" id="cC2" role="group" aria-label="Cor 2"></div></div><div><h3 class="lb">Cor 3 <small>(opcional)</small></h3><div class="sws" id="cC3" role="group" aria-label="Cor 3, opcional"></div></div></div>
          <p class="hint">Toque numa placa para trocar só ela. As cores da tela são uma referência e a espessura aparece ampliada.</p>
        </div>
      </div>
      <aside class="res" aria-live="polite" aria-label="Seu pedido">
        <h2 style="font-size:15px;letter-spacing:.14em;text-transform:uppercase;color:var(--acc-l);font-weight:800">Seu pedido</h2>
        <dl>
          <div><dt>Uso</dt><dd id="rUso">–</dd></div>
          <div><dt>Área</dt><dd id="rArea">–</dd></div>
          <div><dt>Placa</dt><dd id="rPlaca">–</dd></div>
          <div><dt>Desenho</dt><dd id="rDes">–</dd></div>
        </dl>
        <div class="total"><b id="rTotal">–</b><span id="rNota">Informe a área para ver a quantidade de placas.</span></div>
        {orc('LP-CALC', INI + 'um orçamento.', 'Enviar pedido ao vendedor', 'btn btn-acc', ' id="enviar"')}
      </aside>
    </div>
  </section>'''
    return casca(R, 'calculadora/', 'Calculadora de piso de borracha: quantas placas a sua área precisa | Kasfloor',
                 'Informe a área, escolha a placa, a espessura e o desenho do piso de borracha. A calculadora mostra a quantidade de placas e envia o pedido pronto ao vendedor da Kasfloor.',
                 corpo, ['sim.js', 'calc.js'], crumb='Calculadora')


# ====================================================================== GRAVAÇÃO
def grava(rel, txt):
    p = os.path.join(SAIDA, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(txt)


if not PREVIA:
    shutil.rmtree(SAIDA, ignore_errors=True)
    for d in ('css', 'js', 'img', 'fonts'):
        shutil.copytree(os.path.join(RAIZ, d), os.path.join(SAIDA, d), ignore=shutil.ignore_patterns('manifest.json', 'config.js'))
    shutil.copy(os.path.join(RAIZ, 'servidor', 'proposta.php'), os.path.join(SAIDA, 'proposta.php'))   # só envia depois de preencher DESTINO
    for f in ('favicon.ico', 'favicon-48.png', 'apple-touch-icon.png', 'icon-192.png'):
        shutil.copy(os.path.join(RAIZ, f), os.path.join(SAIDA, f))

paginas = {'index.html': pagina_inicio(), 'normas/index.html': pagina_normas(), 'calculadora/index.html': pagina_calc()}
for k in SEG:
    paginas[k + 'index.html'] = pagina_seg(k)
for rel, txt in paginas.items():
    grava(rel, txt)
grava('js/config.js', CFGTXT)
if PREVIA:
    grava('robots.txt', 'User-agent: *\nDisallow: /\n')
else:
    urls = [''] + ORDEM + ['normas/', 'calculadora/']
    grava('robots.txt', 'User-agent: *\nAllow: /\nDisallow: /orcamento.php\nDisallow: /pre-venda.php\nDisallow: /proposta.php\n\nSitemap: ' + DOMINIO + 'sitemap.xml\n')
    grava('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'  <url><loc>{DOMINIO}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
print('ok', MODO, '->', SAIDA, '|', len(paginas), 'páginas')
