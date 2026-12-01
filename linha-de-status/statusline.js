const { execFileSync } = require('child_process');
const path = require('path');

const ESFORCOS = {
  low: 'Baixo',
  medium: 'Médio',
  high: 'Alto',
  xhigh: 'Muito alto',
  max: 'Máximo',
};

const ESTILO = {
  apagado: '\x1b[2m',
  negrito: '\x1b[1m',
  fim: '\x1b[0m',
};

const VERDE = [63, 185, 80];
const AMARELO = [210, 168, 34];
const VERMELHO = [248, 81, 73];
const LARANJA_CLAUDE = [217, 119, 87];

const CELULAS_BARRA = 10;
const LIMITE_ALERTA = 90;

const SEPARADOR = `${ESTILO.apagado} │ ${ESTILO.fim}`;
const TRAVESSAO = `${ESTILO.apagado} — ${ESTILO.fim}`;

const NUMERO_COMPACTO = new Intl.NumberFormat('pt-BR', { notation: 'compact', maximumFractionDigits: 1 });

function apagado(texto) {
  return `${ESTILO.apagado}${texto}${ESTILO.fim}`;
}

function misturar(de, para, fracao) {
  return de.map((canal, i) => Math.round(canal + (para[i] - canal) * fracao));
}

function rgbDoUso(percentual) {
  if (percentual <= 50) return VERDE;
  if (percentual <= 75) return misturar(VERDE, AMARELO, (percentual - 50) / 25);
  if (percentual < LIMITE_ALERTA) return misturar(AMARELO, VERMELHO, (percentual - 75) / 15);
  return VERMELHO;
}

function corDoTexto([r, g, b]) {
  return `\x1b[38;2;${r};${g};${b}m`;
}

function corDoFundo([r, g, b]) {
  return `\x1b[48;2;${r};${g};${b}m`;
}

function numeroDoUso(percentual) {
  if (percentual >= LIMITE_ALERTA) {
    return `${corDoFundo(VERMELHO)}\x1b[38;2;255;255;255m${ESTILO.negrito} ${percentual}% ${ESTILO.fim}`;
  }
  return `${corDoTexto(rgbDoUso(percentual))}${percentual}%${ESTILO.fim}`;
}

function barraDoUso(percentual) {
  const cheias = Math.min(CELULAS_BARRA, Math.round((percentual / 100) * CELULAS_BARRA));
  const cor = corDoTexto(rgbDoUso(percentual));
  return `${cor}${'▰'.repeat(cheias)}${ESTILO.fim}${apagado('▱'.repeat(CELULAS_BARRA - cheias))}`;
}

function dataEHora(segundos) {
  const data = new Date(segundos * 1000);
  const dia = data.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' });
  const hora = data.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
  return `${dia} às ${hora}`;
}

function duracao(milissegundos) {
  const minutos = Math.floor(milissegundos / 60000);
  if (minutos < 60) return `${minutos} min`;
  const horas = Math.floor(minutos / 60);
  const resto = minutos % 60;
  return resto ? `${horas} h ${resto} min` : `${horas} h`;
}

function situacaoDoGit(pasta) {
  try {
    const saida = execFileSync('git', ['-C', pasta, 'status', '--porcelain=v2', '--branch'], {
      encoding: 'utf8',
      timeout: 1500,
      stdio: ['ignore', 'pipe', 'ignore'],
      windowsHide: true,
    });
    const linhas = saida.split('\n').filter(Boolean);
    const cabeca = linhas.find((linha) => linha.startsWith('# branch.head '))?.slice(14);
    const distancia = /^# branch\.ab \+(\d+) -(\d+)/m.exec(saida);
    return {
      branch: cabeca && cabeca !== '(detached)' ? cabeca : '',
      alterados: linhas.filter((linha) => !linha.startsWith('#')).length,
      aFrente: distancia ? Number(distancia[1]) : 0,
      atras: distancia ? Number(distancia[2]) : 0,
    };
  } catch {
    return null;
  }
}

function marcasDoGit(git) {
  return [
    git.alterados ? `${corDoTexto(AMARELO)}●${git.alterados}${ESTILO.fim}` : '',
    git.aFrente ? `${corDoTexto(VERDE)}↑${git.aFrente}${ESTILO.fim}` : '',
    git.atras ? `${corDoTexto(VERMELHO)}↓${git.atras}${ESTILO.fim}` : '',
  ]
    .filter(Boolean)
    .join(' ');
}

function hora(segundos) {
  return new Date(segundos * 1000).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
}

function rgbDoCache(percentual) {
  if (percentual >= 80) return VERDE;
  if (percentual >= 50) return misturar(AMARELO, VERDE, (percentual - 50) / 30);
  return VERMELHO;
}

function trechoDoModelo(dados) {
  const nome = dados.model?.display_name ?? dados.model?.id;
  if (!nome) return null;
  const nivel = dados.effort?.level;
  const esforco = nivel ? `${TRAVESSAO}Esforço ${ESFORCOS[nivel] ?? nivel}` : '';
  return `${corDoTexto(LARANJA_CLAUDE)}✻${ESTILO.fim} ${ESTILO.negrito}${nome}${ESTILO.fim}${esforco}`;
}

function trechoDoLimite(rotulo, limite) {
  if (typeof limite?.used_percentage !== 'number') return null;
  const percentual = Math.round(limite.used_percentage);
  const quando = limite.resets_at ? `${TRAVESSAO}${apagado(dataEHora(limite.resets_at))}` : '';
  return `${rotulo} ${barraDoUso(percentual)} ${numeroDoUso(percentual)}${quando}`;
}

function tokensDoContexto(contexto) {
  const atual = contexto.current_usage;
  const usados = atual
    ? (atual.input_tokens ?? 0) + (atual.cache_creation_input_tokens ?? 0) + (atual.cache_read_input_tokens ?? 0)
    : contexto.total_input_tokens;
  if (!usados) return '';
  return `${TRAVESSAO}${apagado(NUMERO_COMPACTO.format(usados))}`;
}

function trechoDoContexto(contexto) {
  if (typeof contexto?.used_percentage !== 'number') return null;
  return `Contexto: ${numeroDoUso(Math.round(contexto.used_percentage))}${tokensDoContexto(contexto)}`;
}

function trechoDoProjeto(dados) {
  const pasta = dados.workspace?.project_dir ?? dados.workspace?.current_dir ?? dados.cwd;
  if (!pasta) return null;
  const nome = path.basename(pasta.replace(/[\\/]+$/, '').replace(/\\/g, '/'));
  const git = situacaoDoGit(dados.workspace?.current_dir ?? pasta);
  if (!git?.branch) return `📁 ${nome}`;
  const marcas = marcasDoGit(git);
  return `📁 ${nome}${TRAVESSAO}${git.branch}${marcas ? ` ${marcas}` : ''}`;
}

function trechoDaDuracao(custo) {
  if (typeof custo?.total_duration_ms !== 'number') return null;
  return `◷ ${duracao(custo.total_duration_ms)}`;
}

function trechoDoCache(cache) {
  if (typeof cache?.hit_ratio !== 'number') return null;
  const percentual = Math.round(cache.hit_ratio * 100);
  const numero = `${corDoTexto(rgbDoCache(percentual))}${percentual}%${ESTILO.fim}`;
  let validade = '';
  if (cache.warm === false) validade = `${TRAVESSAO}${apagado('Frio')}`;
  else if (cache.expires_at) validade = `${TRAVESSAO}${apagado(`Esfria às ${hora(cache.expires_at)}`)}`;
  return `Cache: ${numero}${validade}`;
}

function juntar(trechos) {
  return trechos.filter(Boolean).join(SEPARADOR);
}

function linhaDeStatus(dados) {
  return juntar([
    trechoDoModelo(dados),
    trechoDoProjeto(dados),
    trechoDoLimite('Sessão', dados.rate_limits?.five_hour),
    trechoDoLimite('Semana', dados.rate_limits?.seven_day),
    trechoDoContexto(dados.context_window),
    trechoDaDuracao(dados.cost),
    trechoDoCache(dados.prompt_cache),
  ]);
}

let entrada = '';
process.stdin.on('data', (parte) => (entrada += parte));
process.stdin.on('end', () => {
  try {
    process.stdout.write(linhaDeStatus(JSON.parse(entrada)));
  } catch {
    process.stdout.write('Linha de status indisponível');
  }
});
