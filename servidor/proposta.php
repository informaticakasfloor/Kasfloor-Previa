<?php
/**
 * Kasfloor: recebe o formulário "Prefere receber a proposta por e-mail?" (página /kit-condominio/)
 * e manda um e-mail para o comercial. Não grava nenhum dado do cliente no servidor.
 *
 * Como ligar:
 *   1) Preencher DESTINO abaixo com o e-mail que vai receber os pedidos.
 *   2) Subir este arquivo como /proposta.php na pasta do site.
 *   3) No build.py, CONFIG['FORM_URL'] = '/proposta.php' e rodar: python3 build.py producao
 * Enquanto DESTINO estiver vazio, o arquivo responde "formulário desligado" e não envia nada.
 */

const DESTINO   = '';                                   // ex.: 'vendas@kasfloor.com.br' (Gabriel/Márcio definem)
const REMETENTE = 'site@kasfloor.com.br';               // precisa ser um endereço do próprio domínio
const LIMITE_IP_HORA = 5;                               // pedidos por visitante por hora
const LIMITE_DIA     = 80;                              // pedidos no site inteiro por dia (trava contra abuso)
// pasta fora do site (não acessível pelo navegador). Guarda só contadores: horário e um código do IP, sem o IP.
define('PASTA_CONTROLE', dirname(__DIR__) . '/kf_proposta');

date_default_timezone_set('America/Sao_Paulo');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

function sair(int $http, bool $ok, string $erro = ''): void
{
    http_response_code($http);
    echo json_encode($ok ? ['ok' => true] : ['ok' => false, 'erro' => $erro], JSON_UNESCAPED_UNICODE);
    exit;
}

/** Limpa um campo de uma linha: tira quebras de linha e caracteres de controle (evita injeção de cabeçalho). */
function campo(string $nome, int $max): string
{
    $v = $_POST[$nome] ?? '';
    if (!is_string($v)) return '';
    $v = preg_replace('/[\x00-\x1F\x7F]+/u', ' ', $v) ?? '';
    return mb_substr(trim($v), 0, $max);
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') sair(405, false, 'Método não permitido.');
if (DESTINO === '') sair(503, false, 'Formulário desligado. Fale com a gente pelo WhatsApp.');

// o pedido tem de vir de uma página do próprio site
$host   = strtolower(preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST'] ?? ''));
$origem = $_SERVER['HTTP_ORIGIN'] ?? ($_SERVER['HTTP_REFERER'] ?? '');
$hostOrigem = strtolower((string) parse_url($origem, PHP_URL_HOST));
if ($hostOrigem === '' || $hostOrigem !== $host) sair(403, false, 'Pedido recusado.');

// campo-armadilha: gente não vê, robô preenche. Responde "ok" sem enviar nada.
if (campo('site', 200) !== '') sair(200, true);

$nome     = campo('nome', 80);
$empresa  = campo('empresa', 100);
$email    = campo('email', 100);
$telefone = campo('telefone', 20);
$cidade   = campo('cidade', 80);
$previsao = campo('previsao', 60);
$mensagem = $_POST['mensagem'] ?? '';
$mensagem = is_string($mensagem) ? mb_substr(trim(preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]+/u', ' ', $mensagem) ?? ''), 0, 1500) : '';

$permitidas = ['Playground', 'Quadra', 'Academia', 'Salão de festas'];
$areas = $_POST['areas'] ?? [];
$areas = is_array($areas) ? array_values(array_intersect($permitidas, array_filter($areas, 'is_string'))) : [];

if ($nome === '' || $empresa === '' || $cidade === '') sair(422, false, 'Preencha nome, empresa e cidade.');
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) sair(422, false, 'Confira o e-mail.');
if ($telefone !== '' && !preg_match('/^[0-9 ()+.\-]{8,20}$/', $telefone)) sair(422, false, 'Confira o telefone.');
if (preg_match('~https?://|www\.~i', $nome . $empresa . $cidade . $previsao)) sair(422, false, 'Confira os dados.');

// ---- limite de envios (guarda só horário + código do IP) ----
if (!is_dir(PASTA_CONTROLE) && !@mkdir(PASTA_CONTROLE, 0700, true)) sair(500, false, 'Não foi possível enviar agora. Fale com a gente pelo WhatsApp.');
$arq = PASTA_CONTROLE . '/limite.json';
$fp = @fopen($arq, 'c+');
if (!$fp || !flock($fp, LOCK_EX)) sair(500, false, 'Não foi possível enviar agora. Fale com a gente pelo WhatsApp.');
$agora = time();
$lista = json_decode((string) stream_get_contents($fp), true);
$lista = is_array($lista) ? array_values(array_filter($lista, fn($r) => is_array($r) && ($r[0] ?? 0) > $agora - 86400)) : [];
$quem  = substr(hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . '|' . date('Y-m-d') . '|kf'), 0, 16);
$doIp  = count(array_filter($lista, fn($r) => $r[1] === $quem && $r[0] > $agora - 3600));
if ($doIp >= LIMITE_IP_HORA || count($lista) >= LIMITE_DIA) {
    flock($fp, LOCK_UN); fclose($fp);
    sair(429, false, 'Muitos pedidos em pouco tempo. Tente mais tarde ou fale pelo WhatsApp.');
}
$lista[] = [$agora, $quem];
ftruncate($fp, 0); rewind($fp); fwrite($fp, json_encode($lista)); fflush($fp); flock($fp, LOCK_UN); fclose($fp);

// ---- e-mail ----
$linhas = [
    'Pedido de proposta do Kit Condomínio (formulário do site)',
    '',
    'Nome: ' . $nome,
    'Empresa: ' . $empresa,
    'E-mail: ' . $email,
    'Telefone: ' . ($telefone !== '' ? $telefone : 'não informado'),
    'Cidade e estado da obra: ' . $cidade,
    'Previsão da obra: ' . ($previsao !== '' ? $previsao : 'não informada'),
    'Áreas: ' . ($areas ? implode(', ', $areas) : 'não marcou'),
    '',
    'Mensagem:',
    $mensagem !== '' ? $mensagem : '(sem mensagem)',
    '',
    '--',
    'Origem: LP-KIT-FORM · ' . date('d/m/Y H:i'),
    'Para responder, use o botão Responder: a resposta vai para o e-mail do cliente.',
];
$assunto = '=?UTF-8?B?' . base64_encode('Kit Condomínio: proposta para ' . $empresa) . '?=';
$cab = [
    'From: Site Kasfloor <' . REMETENTE . '>',
    'Reply-To: ' . $email,
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
];
$enviou = @mail(DESTINO, $assunto, implode("\r\n", $linhas), implode("\r\n", $cab), '-f' . REMETENTE);
if (!$enviou) sair(500, false, 'Não foi possível enviar agora. Fale com a gente pelo WhatsApp.');
sair(200, true);
