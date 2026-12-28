import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def nome_do_arquivo(indice, rota):
    return f'{indice:03d}_' + re.sub(r'[^\w-]+', '_', rota).strip('_')[:100] + '.json'


def buscar(base, rota):
    try:
        with urlopen(base.rstrip('/') + rota, timeout=30) as resposta:
            status, corpo = resposta.status, resposta.read()
    except HTTPError as erro:
        status, corpo = erro.code, erro.read()
    except (URLError, TimeoutError) as erro:
        return {'rota': rota, 'status': None, 'corpo': str(erro)}
    texto = corpo.decode('utf-8', errors='replace')
    try:
        return {'rota': rota, 'status': status, 'corpo': json.loads(texto, parse_float=str)}
    except ValueError:
        return {'rota': rota, 'status': status, 'corpo': texto}


def capturar(base, arquivo, destino):
    rotas = [r.strip() for r in Path(arquivo).read_text(encoding='utf-8-sig').splitlines() if r.strip()]
    pasta = Path(destino)
    pasta.mkdir(parents=True, exist_ok=True)
    if any(pasta.iterdir()):
        sys.exit(f'{pasta} não está vazia: use uma pasta nova')
    with ThreadPoolExecutor(4) as executor:
        respostas = list(executor.map(lambda r: buscar(base, r), rotas))
    for i, resposta in enumerate(respostas):
        (pasta / nome_do_arquivo(i, resposta['rota'])).write_text(json.dumps(resposta, ensure_ascii=False, indent=1), encoding='utf-8')
    ruins = [r for r in respostas if r['status'] is None or r['status'] >= 400]
    print(f'{len(respostas)} rotas capturadas, {len(ruins)} sem sucesso')
    for r in ruins:
        print(f'- {r["status"]} {r["rota"]}')
    if any(r['status'] is None for r in respostas):
        sys.exit(1)


def diferencas(a, b, caminho=''):
    if type(a) is not type(b):
        yield caminho, a, b
    elif isinstance(a, dict):
        if list(a) != list(b) and set(a) == set(b):
            yield caminho + ' (ordem dos campos)', list(a), list(b)
        for chave in {**a, **b}:
            if chave == 'timestamp':
                continue
            if chave not in a or chave not in b:
                yield f'{caminho}.{chave}', a.get(chave, '(ausente)'), b.get(chave, '(ausente)')
            else:
                yield from diferencas(a[chave], b[chave], f'{caminho}.{chave}')
    elif isinstance(a, list):
        if len(a) != len(b):
            yield f'{caminho} (tamanho)', len(a), len(b)
        for i, (x, y) in enumerate(zip(a, b)):
            yield from diferencas(x, y, f'{caminho}[{i}]')
    elif a != b:
        yield caminho, a, b


def comparar(antes, depois):
    a = {p.name: p for p in Path(antes).glob('*.json')}
    b = {p.name: p for p in Path(depois).glob('*.json')}
    if not a or set(a) != set(b):
        sys.exit(f'as capturas não têm as mesmas rotas: {sorted(set(a) ^ set(b))[:5] or "pasta vazia"}')
    mudaram = 0
    for nome in sorted(a):
        x, y = (json.loads(p.read_text(encoding='utf-8')) for p in (a[nome], b[nome]))
        achadas = list(diferencas(x, y))
        if achadas:
            mudaram += 1
            print(f'\n{x["rota"]}')
            for caminho, antigo, novo in achadas[:10]:
                print(f'  {caminho}: {str(antigo)[:80]} -> {str(novo)[:80]}')
    print(f'\n{len(a)} rotas comparadas, {mudaram} com diferença')
    sys.exit(1 if mudaram else 0)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) == 5 and sys.argv[1] == 'capturar':
        capturar(*sys.argv[2:])
    elif len(sys.argv) == 4 and sys.argv[1] == 'comparar':
        comparar(*sys.argv[2:])
    else:
        sys.exit('uso: comparar_respostas.py capturar <url base> <rotas.txt> <pasta> | comparar <antes> <depois>')
