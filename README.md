<div align="center"> <br> 
  <img align="center" alt="claude-skills" height="150" width="150" src="https://cdn.simpleicons.org/claude" />
</div> 

<br> 

<div align="center">
  Repositório destinado ao armazenamento e organização das minhas Skills do Claude Code, reunindo instruções, padrões e especializações reutilizáveis que definem como o agente deve inspecionar, desenvolver, validar e publicar os meus projetos.
</div> 

 <br> <br> 

## 🚀 Conteúdo do Repositório

O conteúdo é separado por assunto, e cada pasta reúne a skill com tudo o que ela usa (agentes, modelos e scripts):

<br>

| Pasta | O que tem |
|---|---|
| 🧠 `CLAUDE.md` | Instruções globais, válidas para todos os projetos |
| 💻 `desenvolvimento/` | 8 skills de programação: onboarding, classificação, backend Java, interface web, refatoração, testes, revisão e publicação |
| 🎬 `videos/` | 2 skills de vídeo animado (apresentação de projeto e vídeos do Explica Aí) e os 9 agentes da equipe do TikTok |
| ✂️ `cortes/` | A skill de cortes do YouTube para o TikTok, os 5 agentes da equipe e os scripts Python que fazem o trabalho pesado |
| ⚙️ `claude-code/` | Configuração do próprio Claude Code: a linha de status com modelo, projeto, uso da sessão e da semana, contexto e cache |


<br>


## 🧩 Skills Disponíveis

<br>

### 💻 Desenvolvimento

| Skill | Quando é acionada |
|---|---|
| 🗂️ `start-project` | Abrir um repositório desconhecido, auditá-lo e criar ou atualizar o `CLAUDE.md` e o `README.md` a partir de fatos verificados |
| 🔍 `project-classifier` | Classificar o tipo do projeto com base em evidências reais e derivar o fluxo de publicação e as skills que se aplicam |
| ☕ `java-mvc-clean-architecture` | Backend Java / Kotlin / Spring Boot — Spring MVC em camadas como padrão e Clean Architecture (`core` e `infra`) só quando pedida, com SOLID, JPA, transações, DTOs de Request e Response, semântica REST, logs e Docker |
| 🎨 `elite-web-experience` | Qualquer trabalho de interface web — layout, componentes, CSS, tipografia, acessibilidade, responsividade e animações, inclusive as páginas de erro 404, 403 e de falha geral |
| 🧹 `refactor-project` | Limpar e organizar um projeto inteiro sem mudar o comportamento — código sem uso, duplicação, visibilidade, métodos e classes grandes (SOLID) e pastas no padrão do PrismaAPI e do PrismaWeb |
| ✅ `testing` | Definir e executar a estratégia de testes proporcional ao risco da mudança, antes de declarar qualquer trabalho concluído |
| 🕵️ `code-review` | Revisar um diff em busca de regressões, falhas de segurança, perda de dados e regras de negócio quebradas |
| 🚀 `release-project` | Preparar e publicar as mudanças — inspeção do diff, numeração sequencial do commit e escolha entre push direto ou Pull Request |

<br>

### 🎬 Vídeos

| Skill | Quando é acionada |
|---|---|
| 🎞️ `project-video` | Pedido de vídeo de apresentação, demo ou motion graphics — analisa o projeto, destaca as principais ferramentas e renderiza em 4K com Remotion, com GIF para o README |
| 📱 `short-form-video` | Vídeo vertical narrado para TikTok, Reels ou Shorts — roteiro, voz, legendas palavra por palavra e motion graphics em 4K 60 fps, seguindo as correções já feitas e a marca do canal |

<br>

### ✂️ Cortes

| Skill | Quando é acionada |
|---|---|
| ✂️ `youtube-cortes` | Cortes verticais 9:16 de vídeos longos do YouTube para o TikTok, só de fontes com permissão — busca, transcrição na GPU, escolha dos momentos com nota, enquadramento automático, legenda palavra por palavra, capa e descrição com crédito |


<br>


## 🤖 Agentes do TikTok

Equipe que produz os vídeos do canal Explica Aí, em `videos/agentes`, cada agente responsável por uma etapa. A conversa principal faz o papel de **Produtor**: é a única que fala com o usuário, chama cada agente na ordem certa e só segue para a próxima etapa depois da aprovação dele.

<br>

| Agente | O que faz | Modelo |
|---|---|---|
| 📈 `tiktok-analista-tendencias` | Lista os tópicos em alta no Brasil pelo TikTok Studio e confere se as hashtags do post existem | Sonnet · médio |
| 🔎 `tiktok-pesquisador` | Procura vídeos parecidos no TikTok e anota números, transcrição e o que funcionou | Sonnet · médio |
| ✍️ `tiktok-roteirista` | Escreve o roteiro falado de 1:05 a 1:20, com gancho e palavras de destaque | Opus · alto |
| ✅ `tiktok-verificador` | Pesquisa o tema em fontes confiáveis e confere cada fato do roteiro, com link e data | Opus · alto |
| 🎙️ `tiktok-diretor-voz` | Prepara os textos do ElevenLabs com marcações de emoção e confere os MP3s baixados | Sonnet · médio |
| 💬 `tiktok-legendador` | Monta as legendas palavra por palavra sincronizadas com a narração | Sonnet · médio |
| 🎞️ `tiktok-animador` | Descreve o storyboard e depois constrói as cenas em Remotion | Opus · muito alto (subiu após erros) |
| 🎬 `tiktok-editor` | Prepara o projeto, renderiza o piloto em Full HD e o final em 4K 60 fps | Sonnet · médio |
| 🖼️ `tiktok-designer-capa` | Cria a capa 3:4 em 4K e escreve a descrição do post | Opus · médio |

<br>

Os agentes usam as regras da skill `short-form-video` em vez de copiá-las, então uma correção feita na skill vale para todos.


<br>


## ✂️ Agentes de Cortes do YouTube

Equipe que transforma vídeos longos do YouTube em cortes para o TikTok, em `cortes/agentes`, com 4 aprovações (fonte, momentos, pilotos e final). O Produtor continua sendo a conversa principal, e todo trabalho mecânico (baixar, transcrever, cortar, legendar, renderizar) é script Python rodando no PC, para gastar poucos tokens.

<br>

| Agente | O que faz | Modelo |
|---|---|---|
| 🧭 `youtube-cacador` | Procura vídeos em alta e confere a permissão de corte de cada um (licença, regra do canal ou campeonato de cortes) | Sonnet · médio |
| 🎯 `youtube-curador` | Lê o resumo compacto do vídeo, dá nota de 0 a 10 aos momentos e ajusta início e fim | Opus · alto |
| 🎬 `youtube-editor` | Enquadra em 9:16, renderiza pilotos e finais e confere quadros e volume | Sonnet · médio |
| 💬 `youtube-legendador` | Corrige nomes e termos do Whisper e gera a legenda palavra por palavra | Sonnet · médio |
| 🖼️ `youtube-postagem` | Faz a capa, o título-gancho, a descrição com crédito e a ordem de publicação | Opus · médio |

<br>

Os scripts ficam em `cortes/ferramentas` (`buscar`, `baixar`, `transcrever`, `sinais`, `quadros`, `cortar`, `legendar`, `finalizar`, `capa` e `novo_lote`). Eles usam `yt-dlp`, Whisper na GPU, OpenCV com o detector de rostos YuNet, ffmpeg completo e a fonte Anton.


<br>


## 📖 Instruções Globais

O `CLAUDE.md` define o comportamento padrão para todos os projetos. Um `CLAUDE.md` de projeto é mais específico e prevalece quando houver conflito direto.

<br>

* 🎨 **Interface web sempre passa pela `elite-web-experience`**: a skill é invocada antes de criar ou alterar qualquer interface, de uma página inteira a trocar a cor de um botão.

* ✅ **O front valida, a API aplica a regra de negócio**: campo obrigatório, formato e limite são garantidos no front-end antes do envio, e o banco é a rede de segurança. A regra está nas duas skills, `elite-web-experience` e `java-mvc-clean-architecture`.

* 🔎 **O que decide é o resultado, não a descrição do pedido**: corrigir um bug de layout, ajustar um gráfico ou arrumar um alinhamento também contam, porque mudam o que a pessoa vê na tela.

* ⚙️ **Fora da interface, a skill fica de fora**: configuração de build, rotas de API, tipos, mocks de dados, scripts, testes e git.


<br>


## ⚙️ Como Utilizar

No repositório, cada skill fica como `<nome>.md` dentro da pasta do assunto, para facilitar a leitura no GitHub. No Claude Code, as instruções globais vivem em `~/.claude/CLAUDE.md` e cada skill em `~/.claude/skills/<nome>/SKILL.md`.

<br>

🔹 Clonagem
```bash
# Clona o repositório
$ git clone https://github.com/ByGustavoo/Claude.git
```

🔹 Instruções globais
```bash
# Copia as instruções globais para o Claude Code
$ cp Claude/CLAUDE.md ~/.claude/CLAUDE.md
```

🔹 Skills
```bash
# Cria a pasta de cada skill e copia o arquivo como SKILL.md, de todas as pastas de assunto
$ for arquivo in Claude/{desenvolvimento,videos,cortes}/*.md; do
    skill=$(basename "$arquivo" .md)
    mkdir -p ~/.claude/skills/$skill
    cp "$arquivo" ~/.claude/skills/$skill/SKILL.md
  done

# Copia as referências de Java e Web e os scripts de varredura e comparação da refactor-project
$ cp -r Claude/desenvolvimento/refactor-project/* ~/.claude/skills/refactor-project/

# Copia a referência do modo Clean Architecture da java-mvc-clean-architecture
$ cp -r Claude/desenvolvimento/java-mvc-clean-architecture/* ~/.claude/skills/java-mvc-clean-architecture/

# Copia os arquivos-modelo que a project-video e a short-form-video reaproveitam em cada vídeo
$ cp -r Claude/videos/project-video/modelo ~/.claude/skills/project-video/
$ cp -r Claude/videos/short-form-video/modelo ~/.claude/skills/short-form-video/

# Copia o manual da equipe de agentes e o registro de desempenho de cada um
$ cp Claude/videos/short-form-video/*.md ~/.claude/skills/short-form-video/

# Copia o manual da equipe de cortes
$ cp Claude/cortes/youtube-cortes/*.md ~/.claude/skills/youtube-cortes/
```

🔹 Agentes
```bash
# Copia os agentes do TikTok para a pasta de agentes do Claude Code
$ mkdir -p ~/.claude/agents
$ cp Claude/videos/agentes/*.md ~/.claude/agents/

# Copia os agentes de cortes do YouTube
$ cp Claude/cortes/agentes/*.md ~/.claude/agents/
```

🔹 Linha de status
```bash
# Copia o script da linha de status para a pasta de scripts do Claude Code
$ mkdir -p ~/.claude/scripts
$ cp Claude/claude-code/linha-de-status/statusline.js ~/.claude/scripts/
```

```json
// Em ~/.claude/settings.json
"statusLine": {
  "type": "command",
  "command": "node ~/.claude/scripts/statusline.js",
  "refreshInterval": 60
}
```

A linha mostra o modelo e o esforço, a pasta e a branch do git (com arquivos alterados e commits por enviar ou puxar), o uso da sessão e da semana com barra e data de renovação, o contexto, a duração da sessão e o aproveitamento do cache com o horário em que ele esfria. As porcentagens vão do verde ao vermelho conforme o consumo sobe.


<br>


## 📂 Estrutura do Repositório

<br>

```bash
.
├── CLAUDE.md                         Instruções globais: quando acionar a elite-web-experience
├── desenvolvimento
│   ├── start-project.md              Onboarding em um repositório e documentação
│   ├── project-classifier.md         Classificação do projeto e fluxo de release
│   ├── java-mvc-clean-architecture.md   Backend Java e Spring em MVC, com Clean Architecture a pedido
│   ├── java-mvc-clean-architecture
│   │   └── references                Pastas, camadas e exemplos do modo Clean Architecture
│   ├── elite-web-experience.md       Web Design, UX/UI, front-end e acessibilidade
│   ├── refactor-project.md           Limpeza, SOLID e pastas do projeto, sem mudar o comportamento
│   ├── refactor-project
│   │   ├── references                Estrutura de pastas e cuidados de Java e de React
│   │   └── scripts                   Varredura do projeto e comparação das respostas da API
│   ├── testing.md                    Estratégia de testes e validação honesta
│   ├── code-review.md                Revisão de mudanças e caça a regressões
│   └── release-project.md            Commit, push e Pull Request com segurança
├── videos
│   ├── project-video.md              Vídeo de apresentação em 4K com motion graphics
│   ├── project-video
│   │   └── modelo                    Síntese de áudio, animações, texto revelado e GIF
│   ├── short-form-video.md           Vídeo vertical narrado para TikTok, Reels e Shorts
│   ├── short-form-video
│   │   ├── EQUIPE-DE-AGENTES.md      Etapas de aprovação, pastas e roteiro do Produtor
│   │   ├── DESEMPENHO-AGENTES.md     Nível de cada agente, falhas e escaladas
│   │   └── modelo                    iPhone, chat, legendas, voz, revisão e foto de perfil
│   └── agentes                       9 agentes da equipe de vídeos do TikTok
├── cortes
│   ├── youtube-cortes.md             Cortes do YouTube para o TikTok, com permissão e 4 aprovações
│   ├── youtube-cortes
│   │   └── EQUIPE-DE-CORTES.md       Equipe, aprovações, pastas e roteiro do Produtor dos cortes
│   ├── agentes                       5 agentes da equipe de cortes do YouTube
│   └── ferramentas                   Scripts Python dos cortes: busca, download, transcrição, corte, legenda e capa
└── claude-code
    └── linha-de-status
        └── statusline.js             Linha de status do Claude Code: modelo, projeto, uso, contexto e cache
```


<br>


## 🔄 Como as Skills se Combinam

Uma skill raramente age sozinha. Uma tarefa de backend costuma percorrer o caminho completo:

<br>

```bash
project-classifier  →  java-mvc-clean-architecture  →  testing  →  code-review  →  release-project
```

<br>

A leitura acontece **antes** do trabalho, não depois: a função da skill é moldar a abordagem, e aplicá-la retroativamente significa refazer a tarefa.


<br> 
 
## 🖥️ Desenvolvedor

### 🔵 LinkedIn: [Gustavo Correa](https://www.linkedin.com/in/gustavo-chauar-correa-946168269/)
