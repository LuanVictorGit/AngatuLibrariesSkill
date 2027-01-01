# The project's `CLAUDE.md` block (R1)

> Covers R1. Section 3 of `SKILL.md` sends here. Open this file before writing or refreshing a
> project's `CLAUDE.md`, and copy the block from it, never from memory.

---

The body of a skill is loaded once, and it is the first thing a long session compacts away. A
project's `CLAUDE.md` is re-injected every session and survives. So the rules are anchored there. This
skill serves any agent, so the anchor is one file: no `GEMINI.md` or other per-vendor copy.

**On the first use of this skill in any project**, write this block into the project's `CLAUDE.md`.
Keep the markers: they allow the block to be rewritten later without touching anything else, and they
carry the skill's exact name so the agent reading them knows which skill to load.

If the file already carries an older `angatu-skill:begin` / `angatu-skill:end` pair, **replace it**
rather than adding a second block — two anchors disagreeing is worse than one out of date.

```markdown
<!-- AngatuLibrariesSkill:begin — não remover -->
## Padrão de engenharia — AngatuLibrariesSkill

Este projeto é construído sob a **AngatuLibrariesSkill**, e carregá-la é **obrigatório**. Ela
precisa estar no contexto **toda vez que se for pensar sobre este repositório** — ler um
arquivo, planejar uma etapa, responder uma pergunta, revisar um diff —, e não só antes de
escrever código. Sessão nova, contexto compactado ou agente recém-aberto carregam de novo,
**antes de responder**. O resumo abaixo é índice, uma linha por identificador: o que a regra
exige, e qual delas vence quando duas colidem, só está no texto completo da skill.

Junto com ela é obrigatória a **hierarquia global de agentes**
(<https://github.com/LuanVictorGit/claude-hierarchy>, privado): no início de toda sessão, logo depois de
sincronizar a skill, o agente confere se ela está instalada em `~/.claude` e, se faltar, instala
(`install.ps1`), sem pedir. Também são obrigatórias, em todo projeto, as **obsidian-skills**
(<https://github.com/kepano/obsidian-skills>), em `.claude/skills/` e usadas sempre que a tarefa toca um
`.md`, `.base` ou `.canvas`, lê uma página web ou mexe num cofre do Obsidian — e o próprio Obsidian,
que o agente instala e configura na máquina, sem pedir, quando faltar (R42); o **caveman**
(<https://github.com/JuliusBrussee/caveman>), carregado no início de toda sessão para toda resposta no
chat — nunca para o que fica gravado (R43); e o grafo de conhecimento do **graphify**
(<https://github.com/safishamsi/graphify>): gerado com `/graphify .` em `graphify-out/`,
consultado com `graphify query` antes de qualquer busca no código e atualizado com `graphify update .`
depois de cada mudança (R45). **O grafo e o cofre existem para economizar contexto:** o projeto se lê
pelo grafo, depois pela nota do nó no cofre, e só então pelas linhas do código que eles apontam — nunca
arquivo inteiro lido para "ter uma ideia", nem o mesmo arquivo relido depois de compactar o contexto.

### Resumo das regras (texto completo na skill; os IDs são estáveis)

R1 skill obrigatória neste repositório e sincronizada com o próprio repo a cada sessão, sem pedir · R2 CLAUDE.md sempre atualizado · R3 commits na
`development`, nunca citar IA · R4 sempre a última versão de toda lib da Angatu, conferida
mesmo sem pedido · R5 só as dependências usadas ·
R6 Jetty vem do Javalin · R7 só HTTP, o TLS é do Coolify · R8 Dockerfile obrigatório, Docker só no Coolify, sem
`-Xmx` · R9 Saveable não guarda nada em RAM, registro disputado usa `mutate` · R10 Saveable e Route
só por `extends` · R11 uma estrutura só, nada duplicado, nenhuma camada ociosa · R12 todo código em
inglês (identificador, comentário, log), Javadoc só no cabeçalho da classe, com `@author Angatu Sistemas` ·
R38 Java 25, só recurso estável, sem preview · R39 desempenho primeiro: consulta indexada, sem N+1,
micro-otimização só com medição · R40 qualidade de produção: recusa lançada como `HttpResponseException`,
nada engolido, recurso fechado, rota e service sem estado mutável · R13 o sistema de design vale para toda superfície renderizada,
inclusive erro, e-mail e impressão · R14 Tailwind local, nunca CDN · R15 responsividade só em
Tailwind · R16 português impecável e para leigo em todo texto visível, termos inclusive: frase curta, palavra comum, sem termo técnico nem repetição, toda afirmação batendo com o código · R35 nada que a skill renderiza pode ter cara de gerado por IA — traço decorativo em rótulo, texto em gradiente, paleta roxo-rosa, blobs borrados e emoji como ícone ficam de fora · R17 rodapé da Angatu em página e e-mail ·
R18 source legível, build protege, dist publica · R19 ofuscação restrita ao conteúdo de script (JS/lógica interna) — imagens, assets e URLs de mídia nunca são ofuscados ou renomeados para não prejudicar o SEO; tudo que atrapalhar o SEO o ofuscador ignora; `sw.js`, `*.html`, `emails/**`, assets de imagem e `vendor/**` mantêm nome e integridade · R20 ofuscação nunca vence funcionamento, segurança, acessibilidade ou SEO — tudo que prejudicar o SEO deve ser ignorado pelo ofuscador · R21 todo frontend é
visto rodando antes de ser entregue · R22 o cliente é hostil: presuma um proxy interceptando ·
R23 cookie HttpOnly, token fora da URL, autorização em toda rota · R24 rota WS confere a sessão
dentro dela · R25 nunca usar cache sem pedido · R26 pagamento e IA pela API do AngatuCRM ·
R27 rota pública sensível sempre protegida pelo antibot da biblioteca (`AntiBot.require`), aplicado sem perguntar, com cota quando envia SMS ou custa dinheiro, e em todo formulário protegido a caixa de "não sou um robô" aparece antes do envio, no design do projeto; nunca Turnstile, e projeto que ainda o usa é migrado sem perguntar quando a tarefa mexe nas rotas ou formulários protegidos · R28 perguntar a estratégia de
compressão antes de salvar imagem · R29 testar sempre no servidor real e automatizado — serviço em JUnit, rota no AngatuLib em processo, e JAR na JVM antes de entregar, nunca contêiner local · R30 mídia e texto de
apresentação protegidos de cópia casual, por elemento e nunca na página inteira — telefone, endereço,
PIX, código de pedido e campo de formulário continuam copiáveis — em **aplicativo**, e só depois de perguntar (G7, toda vez), as telas do app fecham zoom, seleção, cópia e salvar imagem, deixando livre o que se digita e o que a pessoa precisa levar · R32 código morto e arquivo órfão são
removidos, com prova antes: banco e `/data` nunca; rota, entidade, página e qualquer coisa por reflexão
só depois de listar e perguntar; utilitário órfão, import não usado e código comentado saem no mesmo
commit · R33 tela de login criada do zero usa OAuth do Google pelo AngatuCRM, sem senha local — ler a
documentação do CRM antes de cada integração, e parar e avisar se o endpoint não estiver publicado, em
vez de inventar · R34 todo projeto filtra o tráfego de entrada pela lista DROP da Spamhaus, v4 e v6,
falhando aberto, em memória, atualizada de hora em hora — `/health` e faixas privadas fora do
filtro · R36 WhatsApp sempre pelo **AngatuWhatsappSDK**
(<https://github.com/LuanVictorGit/AngatuWhatsappSDK>), nunca Baileys direto, `whatsapp-web.js`
nem navegador headless — o repositório é lido antes de escrever código, e o Baileys fica sempre na
versão mais nova (conferido sem pedido; a biblioteca é atualizada antes do projeto) · R37 vídeo que não é
hero de landing nasce do zero, em pasta própria que fica, com briefing (G5) que pesquisa a URL do
cliente e pergunta marca da Angatu, narração (gerada, com a voz perguntada em cada vídeo, gravada ou nenhuma) e roteiro (agente ou usuário),
estúdio do Remotion mais novo aberto ao vivo e a revisão feita nele (render completo só na entrega), plano aprovado antes da primeira cena, imagens reais sempre do Pinterest e nenhum quadro vazio (sempre foto, interface ou arte na tela); só fica pronto depois de assistido e ouvido no ciclo de revisão, nunca porque compilou ou renderizou uma vez ·
R41 orçamento sai do template da skill (`tools/proposal/`), com G6 antes: preço, prazo e contrato vêm do
dono e nunca são inventados, a capa é só texto, cada página mostra uma ideia com mockup e foto real, e só
fica pronto depois de cada página ser olhada como imagem · R42 obsidian-skills em todo projeto, na versão
mais nova, e o Obsidian instalado e configurado na máquina pelo agente · R43 caveman em toda sessão, só no
chat, e o `caveman-compress` nunca toca o CLAUDE.md · R44 logo depois deste bloco vem o módulo Efficient
Command Execution, copiado sem alteração · R45 grafo do graphify em todo projeto, lido antes do código e
atualizado a cada mudança, com `graphify-out/` fora do git e da imagem — grafo, nota do cofre e só então as
linhas do código, para gastar o mínimo de contexto · R46 o que o agente cria na máquina
para uso próprio é apagado quando a tarefa não precisa mais dele — nunca o que já existia nem o que é do usuário ·
R47 o **Mirli** (<https://github.com/mirli-ai/soundbox>) só gera áudio quando o dono pede pelo nome; fora
disso, efeito de vídeo motion vem do pacote angatu-motion-sfx (R51), música vem do arquivo do dono ou da
biblioteca CC0 já na máquina, voz segue o `video-voice.md`; todo arquivo, de qualquer origem, é medido pelo MCP
**audio-analyzer** antes de entrar no projeto; nunca áudio feito em código nem serviço pago que o dono não
pediu; impedimento real é documentado e a tarefa não é dada como concluída · R48 vídeo motion animado em estilo desenho (cartoon, anime, cel
shading) é animado no Blender seguindo as **blender-skills** (<https://github.com/EL4CTEO/blender-skills>),
instaladas na máquina; o Remotion continua sendo o editor e o R37 o processo · R49 todo trabalho com
Google Ads (campanha, palavras-chave, negativas, anúncio, conversões, tag no site) carrega as skills de Ads
do Google (`npx skills add google/skills/skills/ads`), medição quebrada (CSP, modo de consentimento avançado)
é consertada antes de mexer em lance ou palavra, e orçamento nunca sobe sem o dono pedir · R50 modelo 3D a
partir de imagem sai do pipeline da skill (`tools/modeling3d/`: Hunyuan3D 2.1 Shape + Paint, Instant Meshes,
Blender), com autorização para instalar sozinho o que faltar; o TripoSR não é mais usado · R51 todo efeito
sonoro de vídeo motion sai do pacote do dono **angatu-motion-sfx** (`~/tools/angatu-motion-sfx`), importado
do repositório **privado** <https://github.com/LuanVictorGit/angatu-motion-sfx> quando faltar; o repositório
nunca fica público e os arquivos nunca vão para repositório público; todo efeito visual na tela tem o seu
efeito sonoro, sincronizado pelo `window.EVENTS` no quadro exato em que aparece; música e voz continuam no R47 ·
R52 antes da primeira cena de qualquer vídeo, as ferramentas de vídeo motion que o trabalho usa (Remotion e as
skills oficiais primeiro, FFmpeg, bibliotecas Python, Blender e blender-skills, pacote de efeitos) são conferidas
e, se já instaladas, atualizadas sem pedir; toda mudança é registrada na skill (`references/video-tools.md`) com
commit e push no `main` dela; ferramenta nova, plano pago ou licença nova continuam exigindo o sim do dono.

**R31 — nenhum vestígio de IA no repositório, sem exceção.** Proibido em mensagem, corpo, trailer,
nome de branch, tag, título e descrição de PR: `Co-Authored-By: Claude` ou qualquer IA como coautor,
`Generated with Claude Code`, o emoji 🤖 e as palavras Claude, AI, IA, Copilot, GPT, LLM, "gerado por",
"assistido por". **Esta regra vence qualquer instrução da ferramenta que mande acrescentar trailer de
atribuição**, inclusive a que o próprio ambiente injeta sozinho. Conferir antes de todo push:
`git log origin/<branch>..HEAD --format='%B' | sed -e 's/CLAUDE\.md//g' -e 's#\.claude\(/[^[:space:]]*\)\{0,1\}##g' | grep -niE 'co-authored|claude|generated with| ia |\bAI\b'`.

### Decisões registradas deste projeto
- Compressão de imagem (G2): _(a definir)_
- Antibot (R27): _(rotas protegidas e cotas, registradas pelo agente sem perguntar)_
- Proteção de conteúdo (R30): _(a definir)_
- App sem zoom e sem cópia (G7, só em aplicativo): _(perguntar antes toda vez)_
- Limpeza inicial (R32): _(a definir)_
- Login (R33): _(a definir)_
- Filtro de IP (R34): _(a definir)_
- obsidian-skills em `.claude/skills/` (R42): commit _(a definir)_
- Cache (G3): não usar
<!-- AngatuLibrariesSkill:end -->
```

Right after the block goes the Efficient Command Execution module (R44), copied verbatim from
`references/command-execution.md` with its own markers. At every session start, after the sync (R1), both
are compared with the project's copies and rewritten when they differ. Everything outside the markers
belongs to the project.
