import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

IGNORAR = {'node_modules', 'build', 'dist', 'target', 'out', '.git', '.gradle', '.idea', '.vite', 'coverage', 'generated'}
PALAVRA = re.compile(r'[A-Za-z_$][\w$]*')
COMENTARIO = re.compile(r'/\*.*?\*/|(?<![:\'"`\w])//[^\n]*', re.S)
LIMITE = 25


def ler(raiz, extensoes):
    achados = {}
    for pasta, subpastas, nomes in os.walk(raiz):
        subpastas[:] = [s for s in subpastas if s not in IGNORAR]
        for nome in nomes:
            if nome.endswith(extensoes):
                caminho = Path(pasta) / nome
                achados[caminho] = caminho.read_text(encoding='utf-8', errors='replace')
    return achados


def mostrar(titulo, linhas):
    if not linhas:
        return
    limite = len(linhas) if '--tudo' in sys.argv else LIMITE
    print(f'\n## {titulo} ({len(linhas)})')
    for linha in linhas[:limite]:
        print(f'- {linha}')
    if len(linhas) > limite:
        print(f'- ... e mais {len(linhas) - limite} (rode com --tudo para ver)')


def linha_de(texto, posicao):
    return texto.count('\n', 0, posicao) + 1


def fechar(texto, abertura):
    nivel, i, aspas = 0, abertura, None
    while i < len(texto):
        c = texto[i]
        if aspas:
            if c == '\\':
                i += 1
            elif c == aspas or (c == '\n' and aspas != '`'):
                aspas = None
        elif c in '"\'`':
            aspas = c
        elif c == '{':
            nivel += 1
        elif c == '}':
            nivel -= 1
            if nivel == 0:
                return i
        i += 1
    return len(texto)


def normalizar(corpo, parametros):
    corpo = re.sub(r'\s+', ' ', corpo).strip()
    for i, nome in enumerate(parametros):
        corpo = re.sub(rf'(?<![\w.]){re.escape(nome)}\b', f'_{i}', corpo)
    return corpo


def duplicados(funcoes):
    grupos = defaultdict(list)
    for onde, corpo, parametros in funcoes:
        for chave in {normalizar(corpo, parametros), normalizar(corpo, [])}:
            if len(chave) >= 50:
                grupos[chave].append(onde)
    maiores = sorted(grupos.items(), key=lambda g: len(g[1]), reverse=True)
    vistos, repetidos = [], []
    for chave, locais in maiores:
        if len(locais) > 1 and not any(set(locais) <= v for v in vistos):
            vistos.append(set(locais))
            repetidos.append((len(locais), len(chave), locais, chave))
    repetidos.sort(key=lambda r: r[0] * r[1], reverse=True)
    return [f'{n}x: {", ".join(v)}\n    {k[:140]}' for n, _, v, k in repetidos]


METODO = re.compile(
    r'^[ \t]+((?:(?:public|private|protected|static|final|default|abstract|synchronized)[ \t]+)*)'
    r'(?:<[^>\n]+>[ \t]+)?([\w.]+(?:<[^;{}()=]*>)?(?:\[\])?)[ \t]+(\w+)[ \t]*\(([^;{}]*?)\)[ \t]*(?:throws[ \t][\w., ]+)?\{', re.M)
CAMPO = re.compile(r'^    private (?:static )?(?:final )?[\w<>\[\], .?]+ (\w+)(?: = |;)', re.M)
RESERVADAS = {'record', 'class', 'enum', 'interface', 'new', 'return', 'else', 'throw', 'if', 'for', 'while', 'switch', 'catch'}


def anotacoes_antes(texto, inicio):
    notas = []
    for linha in reversed(texto[:inicio].rstrip('\n').split('\n')):
        if not linha.strip() or linha.rstrip().endswith((';', '{', '}')):
            break
        notas += re.findall(r'^[ \t]+@(\w+)', linha)
    return notas


def java(raiz, foco):
    arquivos = ler(raiz, ('.java',))
    if not arquivos:
        return
    limpos = {p: COMENTARIO.sub('', t) for p, t in arquivos.items()}
    fichas = {p: Counter(PALAVRA.findall(t)) for p, t in limpos.items()}
    principais = [p for p in arquivos if '/test/' not in p.as_posix()]
    no_principal, no_teste = Counter(), Counter()
    for p in arquivos:
        (no_teste if '/test/' in p.as_posix() else no_principal).update(fichas[p])
    rel = lambda p: p.relative_to(raiz).as_posix()
    no_foco = lambda p: p.is_relative_to(foco)
    citado = {}
    for p, texto in ler(raiz, ('.html', '.jsp', '.ftl', '.xml', '.yaml', '.yml', '.properties', '.sql', '.kts', '.gradle')).items():
        for palavra in set(PALAVRA.findall(texto)):
            citado.setdefault(palavra, p.name)
    aviso = lambda nome: f' (ATENÇÃO: o nome aparece em {citado[nome]})' if nome in citado else ''

    print(f'\n# JAVA: {len(principais)} arquivos principais, {len(arquivos) - len(principais)} de teste')
    imports, campos, sem_uso, so_teste, visiveis, estaticos = [], [], [], [], [], []
    longos, funcoes, classes, dependencias, soltos, fora = [], [], [], [], [], []

    for p in sorted(arquivos):
        t, f = limpos[p], fichas[p]
        if no_foco(p):
            for m in re.finditer(r'^import (?:static )?[\w.]+\.(\w+);', t, re.M):
                if f[m[1]] == 1 or len(re.findall(rf'\b{m[1]}\b', re.sub(r'^import .*$', '', t, flags=re.M))) == 0:
                    imports.append(f'{rel(p)}: {m[1]}')
        if '/test/' in p.as_posix():
            continue

        nome = p.stem
        mapper = '@Mapper' in t
        lombok = re.search(r'@(Getter|Setter|Data|Value|Entity|ConfigurationProperties)\b', t)
        estatica_ok = nome.endswith(('Util', 'Utils', 'Specification', 'Specifications')) or re.search(r'\brecord ' + nome, t) or mapper
        for m in METODO.finditer(t):
            if m[2] in RESERVADAS or m[3] in RESERVADAS:
                continue
            fim = fechar(t, m.end() - 1)
            corpo = t[m.end():fim]
            onde = f'{rel(p)}:{linha_de(arquivos[p], arquivos[p].find(m[0].strip()))} {m[3]}'
            parametros = re.findall(r'(\w+)\s*(?:,|$)', re.sub(r'<[^()]*?>', '', m[4]))
            funcoes.append((f'{nome}.{m[3]}', corpo, parametros, p))
            if not no_foco(p):
                continue
            tamanho = corpo.count('\n')
            if tamanho > 30:
                longos.append((tamanho, onde))
            notas = anotacoes_antes(t, m.start())
            if notas or (mapper and 'default' in m[1]) or m[3] == 'main':
                continue
            if no_principal[m[3]] == 1:
                (so_teste if no_teste[m[3]] else sem_uso).append(onde + aviso(m[3]))
            elif 'public' in m[1] and no_principal[m[3]] == f[m[3]] and not no_teste[m[3]]:
                visiveis.append(onde + aviso(m[3]))
            if 'private' in m[1] and 'static' in m[1] and not estatica_ok:
                estaticos.append(onde)

        if not no_foco(p):
            continue
        if not lombok:
            campos += [f'{rel(p)}: {m[1]}' for m in CAMPO.finditer(t) if f[m[1]] == 1]
        if no_principal[nome] == f[nome] and not re.search(r'^@(?!Getter|Setter|Data|Builder|RequiredArgs|AllArgs|NoArgs|Schema)\w+', t, re.M) and not nome.endswith('RepositoryImpl'):
            classes.append(rel(p) + (' (só os testes usam)' if no_teste[nome] else '') + aviso(nome))
        injetadas = len(re.findall(r'^    private final \w+ \w+;', t, re.M))
        total = arquivos[p].count('\n') + 1
        if (injetadas > 7 or total > 400) and not nome.endswith('Docs'):
            dependencias.append((total, f'{rel(p)}: {total} linhas, {injetadas} dependências'))
        partes = p.as_posix().split('/')
        if partes[-2] in ('controller', 'service', 'repository', 'dto', 'entity', 'mapper') and 'exceptions' not in partes:
            soltos.append(rel(p))
        if re.search(r'^(?:public )?(?:record|enum) ', t, re.M):
            if any(x in partes for x in ('controller', 'service', 'repository')):
                fora.append(rel(p))

    mostrar('Imports sem uso', imports)
    mostrar('Campos privados sem uso', campos)
    mostrar('Métodos sem nenhuma referência', sem_uso)
    mostrar('Métodos que só os testes chamam', so_teste)
    mostrar('Classes sem referência', classes)
    mostrar('public usado só na própria classe', visiveis)
    mostrar('private static que podia ser de instância', estaticos)
    mostrar('Métodos com o mesmo corpo', duplicados([(a, b, c) for a, b, c, p in funcoes if no_foco(p)] if foco != raiz else [x[:3] for x in funcoes]))
    mostrar('Métodos longos (mais de 30 linhas)', [f'{n} linhas: {o}' for n, o in sorted(longos, reverse=True)])
    mostrar('Classes grandes ou com muitas dependências', [x for _, x in sorted(dependencias, reverse=True)])
    mostrar('Arquivos sem o pacote do recurso', soltos)
    mostrar('Records e enums fora de model/dto e enums', fora)


FUNCAO = re.compile(r'^(?:export )?(?:default )?(?:async )?function (\w+)(?:<[^>\n]*>)?\(', re.M)
SETA = re.compile(r'^(?:export )?const (\w+)[^=\n]*= (?:async )?\([^\n]*=> \{[ \t]*$', re.M)
EXPORTADO = re.compile(r'^export (?:default )?(?:async )?(?:const|let|function|type|interface|class|enum) (\w+)', re.M)
CAMINHO = re.compile(r'''(?:from|import|import\()\s*['"]([^'"]+)['"]''')


def web(raiz, foco):
    fontes = ler(raiz, ('.ts', '.tsx', '.js', '.jsx', '.mjs'))
    codigo = {p: t for p, t in fontes.items() if not p.name.endswith('.d.ts') and '.config.' not in p.name}
    pacotes = [p for p in ler(raiz, ('package.json',))]
    if not pacotes:
        return
    limpos = {p: COMENTARIO.sub('', t) for p, t in codigo.items()}
    fichas = {p: Counter(PALAVRA.findall(t)) for p, t in limpos.items()}
    rel = lambda p: p.relative_to(raiz).as_posix()
    no_foco = lambda p: p.is_relative_to(foco)
    teste = lambda p: bool(re.search(r'\.(test|spec)\.', p.name))
    onde_aparece = defaultdict(set)
    for p, f in fichas.items():
        for palavra in f:
            onde_aparece[palavra].add(p)

    print(f'\n# WEB: {len(codigo)} arquivos')
    exportados, internos, orfaos, funcoes, longas, grandes = [], [], [], [], [], []
    alvos = {Path(c).name.rsplit('.', 1)[0] if c.endswith(('.ts', '.tsx', '.js', '.jsx')) else Path(c).name for t in limpos.values() for c in CAMINHO.findall(t)}
    pastas_importadas = alvos
    entradas = ' '.join(ler(raiz, ('.html',)).values()) + ' '.join(p.read_text(encoding='utf-8') for p in pacotes)

    for p in sorted(codigo):
        t, f = limpos[p], fichas[p]
        if not no_foco(p) or teste(p):
            continue
        for m in EXPORTADO.finditer(t):
            fora = {q for q in onde_aparece[m[1]] if q != p and q.name not in ('index.ts', 'index.js')}
            if not fora and p.stem not in ('index', 'main'):
                (internos if f[m[1]] > 1 else exportados).append(f'{rel(p)}: {m[1]}')
        nome = p.parent.name if p.stem == 'index' else p.stem
        if nome not in pastas_importadas and p.name not in entradas and p.stem != 'main' and '/src/' in p.as_posix():
            orfaos.append(rel(p))
        total = codigo[p].count('\n') + 1
        if total > 400:
            grandes.append((total, f'{rel(p)}: {total} linhas'))
        for padrao in (FUNCAO, SETA):
            for m in padrao.finditer(t):
                quebra = t.find('{\n', m.start())
                if quebra < 0:
                    continue
                fim = t.find('\n}', quebra)
                corpo = t[quebra + 1:fim]
                assinatura = t[m.start():quebra]
                parametros = re.findall(r'[(,{]\s*(\w+)\s*[:?,)}]', assinatura)
                funcoes.append((f'{p.stem}.{m[1]}', corpo, parametros))
                tamanho = corpo.count('\n')
                if tamanho > (150 if p.suffix in ('.tsx', '.jsx') else 40):
                    longas.append((tamanho, f'{rel(p)} {m[1]}'))

    literais = defaultdict(set)
    for p, t in limpos.items():
        if no_foco(p) and not teste(p):
            for m in re.finditer(r"""(['"`])([^'"`\n]{18,})\1""", t):
                antes = t[max(0, m.start() - 12):m.start()]
                if not re.search(r'(from|import\(?|className=\{?)\s*$', antes) and re.search(r'[a-z]', m[2]) and not re.search(r'^[\s,;:)]|=$|:\s*$', m[2]):
                    literais[m[2]].add(p)
    repetidos = sorted(((len(v), k) for k, v in literais.items() if len(v) >= 4), reverse=True)

    css, sem_import, dinamicos = [], [], 0
    for p, t in sorted(ler(raiz, ('.module.css', '.module.scss')).items()):
        if not no_foco(p):
            continue
        usuarios = [u for u in limpos.values() if p.name in u]
        if not usuarios:
            sem_import.append(rel(p))
            continue
        apelidos = {m[1] for u in usuarios for m in re.finditer(rf'import (?:\* as )?(\w+) from [^\n]*{re.escape(p.name)}', u)}
        if any(re.search(rf'\b{a}(?:\[(?![\'"])|\s*[,)}}])', u) for a in apelidos for u in usuarios):
            dinamicos += 1
            continue
        corpo = re.sub(r'/\*.*?\*/|:global\([^)]*\)|url\([^)]*\)|"[^"]*"|\'[^\']*\'', '', t, flags=re.S)
        for classe in sorted(set(re.findall(r'\.([a-zA-Z_][\w-]*)', corpo))):
            if not any(re.search(rf'\b{re.escape(classe)}\b', u) for u in usuarios):
                css.append(f'{rel(p)}: .{classe}')

    pacotes_sem_uso = []
    for pacote in pacotes:
        texto = ' '.join(t for p, t in fontes.items() if p.is_relative_to(pacote.parent))
        dados = json.loads(pacote.read_text(encoding='utf-8'))
        comandos = ' '.join(dados.get('scripts', {}).values())
        for dep in {**dados.get('dependencies', {}), **dados.get('devDependencies', {})}:
            if dep.startswith('@types/') or dep in ('typescript', 'react-dom') or dep.split('/')[-1] in comandos:
                continue
            if not re.search(rf'''['"]{re.escape(dep)}(?:/[^'"]*)?['"]''', texto):
                pacotes_sem_uso.append(f'{rel(pacote)}: {dep}')

    mostrar('Dependências do package.json sem import', pacotes_sem_uso)
    mostrar('Arquivos que ninguém importa', orfaos)
    mostrar('Exports que ninguém usa', exportados)
    mostrar('Exports usados só no próprio arquivo (o código é usado, só o export sobra)', internos)
    mostrar('CSS Modules sem import', sem_import)
    mostrar('Classes CSS sem uso', css)
    if dinamicos:
        print(f'\n({dinamicos} CSS Modules pulados: as classes são escolhidas em tempo de execução, confira à mão)')
    mostrar('Funções com o mesmo corpo', duplicados(funcoes))
    mostrar('Texto repetido em 4 ou mais arquivos', [f'{n} arquivos: {k[:110]}' for n, k in repetidos])
    mostrar('Arquivos grandes (mais de 400 linhas)', [x for _, x in sorted(grandes, reverse=True)])
    mostrar('Funções longas', [f'{n} linhas: {o}' for n, o in sorted(longas, reverse=True)])


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    argumentos = [a for a in sys.argv[1:] if a != '--tudo']
    if not argumentos or not Path(argumentos[0]).is_dir():
        sys.exit('uso: varrer.py <raiz do projeto> [subpasta] [--tudo]')
    raiz = Path(argumentos[0]).resolve()
    foco = raiz
    if len(argumentos) > 1:
        pedido = argumentos[1].strip('/\\')
        opcoes = [raiz / pedido] if (raiz / pedido).exists() else [p for p in raiz.rglob(pedido) if p.is_dir() and not IGNORAR & set(p.parts) and '/test/' not in p.as_posix()]
        if len(opcoes) != 1:
            sys.exit(f'subpasta "{pedido}": {len(opcoes)} encontradas ' + ', '.join(map(str, opcoes[:5])))
        foco = opcoes[0].resolve()
    print('Candidatos, não veredictos: confirme cada um antes de mexer.')
    java(raiz, foco)
    web(raiz, foco)


main()
