# Site Kasfloor (prévia)

Site da Kasfloor em páginas estáticas: HTML, CSS e JavaScript puros, sem framework e sem nada de terceiros no carregamento.
Este repositório é público e serve só a **prévia** (GitHub Pages). Não colocar senha, token ou dado de cliente aqui.

- Prévia: https://informaticakasfloor.github.io/Kasfloor-Previa/
- Site no ar (produção): https://kasfloor.com.br (HostGator/cPanel). Subir lá é manual e só o Gabriel faz.

## Como mexer

| Quero… | Onde |
|---|---|
| Mudar um texto, uma pergunta, um botão | `build.py` (dicionário `SEG` para as páginas de linha; funções `pagina_*` para as outras) |
| Trocar ou adicionar foto | pôr o original em `src-img/` e rodar `python3 tools/images.py` |
| Mudar cor, tamanho, espaçamento | `css/site.css` |
| Ligar o Google Ads, o formulário, o CNPJ no rodapé | `CONFIG` e `CNPJ` no começo do `build.py` |
| Mudar o simulador de piso | `js/sim.js` (usado na página inicial e na calculadora) |

Depois de qualquer mudança:

```
python3 build.py previa      # gera as páginas da prévia (nesta pasta)
python3 tests/smoke.py       # teste automático: tem de terminar em TUDO CERTO
git add -A && git commit -m "o que mudou" && git push
```

Para o site no ar:

```
python3 build.py producao            # gera o pacote em ./_producao
python3 tests/smoke.py producao      # tem de terminar em TUDO CERTO
```

e subir o conteúdo de `_producao/` na pasta do site, sem apagar `orcamento.php`, `pre-venda.php`, `regional/`,
`politica-de-privacidade/` nem o `.htaccess` (colar nele o trecho de `servidor/htaccess-trecho.txt`).

## Pastas

```
build.py            gera todas as páginas (textos ficam aqui)
css/site.css        visual
js/site.js          tudo o que toda página usa: botões de orçamento (rodízio), menu, cookies, pixel, formulário
js/sim.js           simulador de piso em 3D (desenho, cores, espessura)
js/home.js          animações da página inicial
js/calc.js          calculadora de placas
js/config.js        gerado pelo build.py (não editar)
img/                fotos já convertidas (geradas por tools/images.py)
src-img/            fotos originais
fonts/              fonte Archivo (licença OFL junto)
servidor/           arquivos que só valem no servidor: proposta.php e trecho do .htaccess
tests/smoke.py      teste automático
```

## Regras do conteúdo (o teste confere parte delas)

- Sem preço, sem depoimento, sem promessa de frete, prazo ou pedido mínimo.
- Sem "isolamento acústico", decibéis, "antichamas", "maior fabricante".
- Endereço sempre Rua Marinópolis, 648. Atendimento de segunda a sexta, das 7h30 às 16h54.
- Todo botão de orçamento passa pelo rodízio (`/orcamento.php?o=CODIGO&t=MENSAGEM`), nunca direto para um número.
- Pixel da Meta e tag do Google só carregam depois do "Aceitar" no aviso de cookies.

## O que o teste confere

Em todas as páginas, no computador (1440 px) e no celular (390 px): nenhum erro no navegador, nenhum pedido a outro
site, nenhum link interno quebrado, nenhuma imagem quebrada ou sem descrição, um título principal por página, títulos e
descrições diferentes entre as páginas, nada rolando para o lado, nenhum texto proibido. Confere também o simulador
(desenho, cores, espessura, teclado), a conta da calculadora, o formulário do Kit Condomínio e, na produção, o aviso de
cookies e os eventos do pixel (Contato em todo clique, Lead uma vez por visita).

O teste roda no Chromium. **Não cobre Safari/iPhone**: isso precisa ser visto num aparelho de verdade.
