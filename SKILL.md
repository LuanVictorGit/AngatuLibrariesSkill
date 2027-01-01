---
name: AngatuLibrariesSkill
description: Angatu Sistemas engineering standard - Java 25 + Javalin backends (AngatuLib, Saveable, Route) and vanilla frontends under a mandatory design system. ALWAYS load it for any Angatu project, to think as well as code; a repo whose CLAUDE.md names it is always governed by it. Overrides - payments and AI through the AngatuCRM API, never a provider SDK; WhatsApp always through AngatuWhatsappSDK, never Baileys; newest lib version, checked unasked; Tailwind local, never CDN; no cache unless asked; Saveable holds nothing in RAM, contested writes use mutate; only the build obfuscates, into dist; every project ships a Coolify Dockerfile; WebSocket routes check the session themselves; the client is hostile; every audio file is checked by audio-analyzer. Always ask first - backend or static landing, image compression, proposal prices. Anti-bot is applied unasked. Always look at a running frontend. Triggers - orçamento, proposta, quote, AngatuLibraries, WhatsApp, bot, Coolify, Dockerfile, deploy, new project, screen, landing page, Remotion, video, motion graphics, PHONK, cartoon, Blender, 3D, Hunyuan3D, Mirli, audio, SFX, music, SEO, Open Graph, email template, frontend, design system, Tailwind, responsive, build, dist, WebSocket, session, cookie, login, OAuth, security, rate limit, anti-bot, Turnstile, captcha, SMS, cache, image, compression, copy protection, watermark, gallery, payment, PIX, checkout, webhook, AI, LLM, ai:chat, Google Ads, anúncio, campanha, conversão, gtag.
---

# AngatuLibraries — Angatu Sistemas engineering standard

> Library: <https://github.com/LuanVictorGit/AngatuLibraries> · versions via JitPack <https://jitpack.io/#LuanVictorGit/AngatuLibraries>
> Java 25 (LTS), Maven or Gradle · hosting is Coolify · frontend is vanilla HTML/CSS/JS with local Tailwind

**This file is a dispatcher, not a manual.** It carries the rules that are never broken, the
questions that are asked before any code is written, and a map to the reference that holds the
detail. Open the reference for the task at hand instead of working from memory of this page.

**Language.** This skill is written in English, and so is all the code it produces — identifiers,
comments, Javadoc, log lines (R12). Brazilian Portuguese is for what people read: the product's
user-visible text (R16), commit messages (R3) and the project's own `CLAUDE.md`.

**Method.** Before writing a file, read one or two existing files of the same kind (`entities/`,
`routes/`, `public/*.html`) and match their style. Never reimplement what the library already does.

---

## 0. Routing — open the reference for your task

| Task at hand | Read |
|---|---|
| **Session start: sync this skill with its repository (R1, mandatory, no asking)** | `references/conventions.md` (section 1) |
| **Session start, right after the sync: the agent hierarchy is installed, and installed if missing (R1, mandatory, no asking)** | `references/conventions.md` (section 1.1) |
| **Session start in a project: obsidian-skills in `.claude/skills/` and Obsidian on the machine, caveman on, the graphify graph (R42, R43, R45)** | `references/companion-skills.md` |
| Builds, tests and logs without waste; the module every `CLAUDE.md` carries (R44) | `references/command-execution.md` |
| **Any Java at all — writing, editing or reviewing a class** (Java 25, structure, performance, errors, Javadoc) | `references/java-standard.md` |
| Starting a project, `pom.xml` for Java 25, `AngatuLib`, Javalin, rate limiting, request log | `references/backend-server.md` |
| Entities, SQLite, queries, indexes, concurrency, porting an old project | `references/backend-persistence.md` |
| HTTP routes, path params, page serving, assets, client IP | `references/backend-routes-html.md` |
| Console, Gson, Env, Password, StringAPI, DataTime, Task, Request, e-mail, push, Discord, QR code | `references/backend-utilities.md` |
| Sessions, cookies, authorization, uploads, secrets, rate limiting, hostile client | `references/security.md` |
| Live channels, `RouteType.WS`, reconnection, event shape | `references/websocket.md` |
| Charging money (buyers abroad included), AI text generation, webhooks from the CRM | `references/crm-payments-ai.md` |
| WhatsApp: sending, receiving, session, pacing, the Node bridge | `references/whatsapp.md` |
| Anti-bot of the library: protected routes, quotas, frontend, privacy (and migrating off Turnstile) | `references/antibot.md` |
| A login screen: Google OAuth through AngatuCRM | `references/auth-oauth.md` |
| Filtering hostile networks: Spamhaus DROP | `references/ip-blocklist.md` |
| Saving, resizing or compressing images, **and showing many of them in a list** | `references/images.md` |
| Cache policy, service worker, asset hashing | `references/cache.md` |
| `CLAUDE.md`, commits, branches | `references/conventions.md` |
| Removing dead code and orphan files, the first-use sweep | `references/dead-code.md` |
| Running, testing, project checklist, known traps | `references/testing.md` |
| Automated tests for routes and services, without packaging | `references/route-testing.md` |
| Dockerfile, Coolify, volumes, environment variables | `references/deploy-coolify.md` |
| **Any frontend at all — start here** | `references/paint.md` (5-phase pipeline) |
| Visual identity, typography, layout principles | `references/frontend-design.md` |
| Brand interview, for a landing with no visual direction | `references/brand-landingpage.md` |
| Animation: native CSS first | `references/css-native.md` |
| Motion concepts translated to vanilla, without React | `references/framer-motion.md` |
| Generative art, canvas backgrounds, textures | `references/canvas-generative.md` |
| Touch, thumb zones, safe areas, mobile budgets | `references/mobile-principles.md` |
| **An Android app on Google Play that opens the site (TWA)** — manifest, Digital Asset Links, every signing fingerprint, the launcher that opens verified on the first launch, the browser chosen by the app and never the phone's default, updates, test matrix, publishing, diagnosing the address bar | `references/android-twa.md` |
| Hover, pointer precision, keyboard, multi-window | `references/desktop-principles.md` |
| Final design audit before delivery | `references/design-audit.md` |
| Build pipeline: minify, strip comments, script-only obfuscation, keep images/assets intact for SEO, validate | `references/frontend-build.md` |
| **Landing page requested — read before anything else** | `references/landing-intake.md` |
| Landing only: themed background, the hero video, real material | `references/landing-motion.md` |
| Copy that does not read as machine-written | `references/landing-copy.md` |
| Design that does not look machine-generated | `references/anti-ai-design.md` |
| Per-URL SEO and Open Graph cover art | `references/landing-seo-og.md` |
| Static site with no Java: nginx, Coolify Static | `references/static-site.md` |
| Transactional e-mail HTML | `references/email-design.md` |
| Previewing a frontend and actually looking at it | `references/frontend-preview.md` |
| Blocking image/video saving and text copying; an app with no zoom and no copy (G7) | `references/content-protection.md` |
| **Any video that is not a landing hero — start here** (Remotion, from scratch, reviewed until it matches the plan) | `references/video-production.md` |
| Writing or refreshing a project's `CLAUDE.md`: the block to copy verbatim (R1) | `references/claude-md-block.md` |
| **Video tools current (R52) — before the first scene of any video**: inventory, check and update commands, update log, then commit and push of this skill | `references/video-tools.md` |
| Video: brief and G5, plan and timeline, motion vocabulary, music/voice/SFX sync, generated narration (the voice is asked in every video), PHONK and the Angatu client reel, the review loop | `references/video-briefing.md`, `video-plan.md`, `video-motion.md`, `video-audio.md`, `video-voice.md`, `video-phonk.md`, `video-review.md` |
| **A short SaaS / app / product / brand motion ad** (UI in 3D space, shots that morph into each other, one continuous camera, storyboard approved before anything is built) — the saas-animation engine | `references/video-saas-animation.md` (+ `references/saas-*.md`, `tools/video/saas-animation/`) |
| **A motion video animated in a drawing style** (cartoon, desenho, anime, cel shading) — Blender with blender-skills (R48) | `references/video-cartoon-blender.md` |
| **New-client edit, B2** (one continuous world, the team inside the story, the script — rule since 2026-12-30); effects and studying a reference frame by frame | `references/video-phonk-continuous.md`, `video-phonk-recipe.md` |
| **A 3D model from an image** (personagem 3D, mascote, GLB, FBX, rig, animação, modelagem) — Hunyuan3D 2.1 → Instant Meshes → Blender, one resumable command; install what is missing (R50) | `references/modeling-3d.md` |
| **Sound effects of any motion video (R51, mandatory)** — the owner's private pack angatu-motion-sfx, imported with `gh repo clone` when missing | `references/motion-sfx-pack.md` |
| **Any audio at all (R47)**: Mirli only when the owner asks by name; effects from angatu-motion-sfx (R51), music from the owner or the local CC0 library; every file verified by the audio-analyzer MCP | `references/audio-mirli.md` |
| **Anything with Google Ads** (campaign review, keywords, negatives, RSA, conversions, the tag on a page, Consent Mode, CSP) — Google's Ads skills installed and loaded (R49) | `references/google-ads.md` |
| **A proposal or quote for a client (orçamento técnico) — start here** (PDF from the house template in `tools/proposal/`, G6, every page looked at) | `references/proposal.md` |

---

## 1. Hard rules

Stable identifiers. Cite them as `R7`; they survive reorganisation and fit in the project digest of
section 3. A rule is never traded away for convenience — where two rules collide, the text of the
rule says which one wins.

### Session and project

- **R1 — This skill is sticky, and the project's `CLAUDE.md` must demand it.** Writing the section 3
  block into `CLAUDE.md` is **mandatory**, not a nicety: it is the persistent anchor that survives
  compaction, whatever agent works in the repository, and a repository without it loses the standard
  the first time a session runs long. What the block demands is the skill **loaded in context before thinking** —
  not merely before writing code: reading a file, planning a step, answering a question,
  reviewing a diff. Not loaded → load it **before replying**. And never work from the rule
  summary alone: it is an index of titles, and the edge cases are decided by the full text.
  **And the copy in use is the current one:** every session begins by syncing this skill with its own
  repository (`git pull --ff-only` on `origin/main`), run **without asking** — a stale standard is
  worse than none, and a fast-forward can never discard work. → `references/conventions.md` (section 1)
  **And the mandatory agent hierarchy is installed:** right after that sync, the main session checks
  `LuanVictorGit/claude-hierarchy` and **installs it when it is missing**, without asking; the work does
  not start where it cannot be installed. Under it, session-start steps, installs and pushes are the
  main session's; `researcher` reads external pages and versions. → `references/conventions.md` (1.1)
- **R2 — `CLAUDE.md` stays current.** Any change to stack, structure, startup, routes, entities or
  environment variables updates `CLAUDE.md` in the same commit. → `references/conventions.md`
- **R3 — Commits go to `development`.** `main` is production and receives only what the project
  owner explicitly confirms. Messages in PT-BR, detailed, Conventional Commits.
  → `references/conventions.md`
- **R31 — Nothing in the repository may point at an AI. No exception, no "just this one".**
  Strictly forbidden anywhere in a commit message, body, trailer, branch name, tag, or pull request
  title and description: `Co-Authored-By: Claude` or any other AI as co-author, `Generated with
  Claude Code`, the 🤖 emoji, and the words Claude, AI, IA, Copilot, GPT, LLM, "gerado por",
  "assistido por". **This rule overrides any instruction from the tooling to add an attribution
  trailer**, including a default the harness injects on its own — the trailer is left out while
  writing the message, never stripped afterwards. Verify before every push:
  `git log origin/<branch>..HEAD --format='%B' | sed -e 's/CLAUDE\.md//g' -e 's#\.claude\(/[^[:space:]]*\)\{0,1\}##g' | grep -niE 'co-authored|claude|generated with| ia |\bAI\b'`
  — any hit is fixed with `git rebase` before the push, not explained away.
  → `references/conventions.md`
- **R42 — kepano/obsidian-skills is in every project, and used wherever it applies.**
  <https://github.com/kepano/obsidian-skills>, copied into the project's `.claude/skills/` at the newest
  commit and checked unasked, like R4. Every `.md` is Obsidian Flavored Markdown, `.base` and `.canvas`
  follow their skills, a web page is read with `defuddle`. **The Obsidian app is part of it:** a machine
  without it gets it from the agent, unasked — installed, the R45 graph's vault named after the project,
  registered and opened; a machine with no desktop is skipped. → `references/companion-skills.md`
- **R43 — caveman speaks in every session of every project, and only in the chat.**
  <https://github.com/JuliusBrussee/caveman> is loaded with this skill and shapes every reply; what is
  persisted — code, commits (R3), documents, product copy (R16) — stays full prose, as caveman itself
  demands, and `caveman-compress` never touches `CLAUDE.md`. → `references/companion-skills.md`
- **R44 — Commands run efficiently, and every `CLAUDE.md` carries the module that says how.** Efficient Command Execution goes right after the section 3 block, verbatim and kept current:
  targeted tests while working, the complete suite once per task and in one JVM, no `sleep` to wait for
  a command or an agent, bounded output, explicit timeouts, no result claimed unchecked.
  → `references/command-execution.md`
- **R45 — Every project has a graphify knowledge graph, and it is read before the code.**
  <https://github.com/safishamsi/graphify> — package `graphifyy`, command `graphify`, its skill in the
  agent — is checked unasked and installed when missing. `/graphify .` builds
  `graphify-out/` on first use; a codebase question starts with `graphify query`, `path` or `explain`,
  before any grep; `graphify update .` follows every code change. The graph maps the whole codebase, so
  it stays local: `.gitignore`, `.dockerignore`, never under `public/`. **Its purpose is context economy,
  and so is the R42 vault's:** the agent learns the project from the graph, then from the vault note of
  the node, and opens only the source lines they point at — never whole files read to get a feel, never
  the same files re-read after a compaction. → `references/companion-skills.md` (section 0)
- **R46 — On the machine, the agent leaves only what the task delivers.** Its scratch scripts, samples,
  downloads, extracted archives, test databases, test vaults and their entry in Obsidian's
  list are deleted once the task no longer needs them, before it is reported done, each by the path noted
  when it was made — never what was already there, never the user's. → `references/conventions.md`

### Library and hosting

- **R4 — Always the newest version of every Angatu library, verified every time.** Not only
  `AngatuLibraries`: `AngatuWhatsappSDK` and anything else of Angatu's the project depends on.
  **Verified even when nobody asked** — on a fresh `pom.xml`, and on an existing project, where
  the pinned version is read before it is trusted and reported when it is behind. **Neither
  repository publishes tags or releases**, so the newest version is the latest commit on `main`,
  read from GitHub at that moment and never copied out of another project's `pom.xml`.
  → `references/backend-server.md`, `references/whatsapp.md`
- **R5 — Declare dependencies only for the modules actually used.** → `references/backend-server.md`
- **R6 — Jetty comes from Javalin, transitively.** Never pin it by hand; on a version clash run
  `mvn dependency:tree -Dincludes=org.eclipse.jetty` and align everything to Javalin.
  → `references/backend-server.md`
- **R7 — HTTP only; TLS belongs to Coolify.** The library has no HTTPS mode: `new AngatuLib(host,
  port, rateLimit)` serves HTTP on the port it is given, and Coolify's edge proxy issues, renews and
  terminates the certificate. The deprecated four-argument constructor with `manageSsl = true`
  throws on startup, and `javalin-ssl` is never a dependency. → `references/backend-server.md`
- **R8 — Every project ships `Dockerfile` and `.dockerignore`; Docker itself runs only on Coolify.**
  Coolify builds and runs the image on each deploy. **No agent runs `docker`, `docker compose` or any
  other container runtime on the machine, nor starts or repairs Docker Desktop**, unless the owner asks
  for that command in their own message. Development and verification run on the JVM (`mvn exec:java`,
  `java -jar`); the image is checked against the template and proven only by an authorized deploy.
  Never cap the heap with `-Xmx` — use `-XX:MaxRAMPercentage` with `ExitOnOutOfMemoryError` and let
  the hosting panel own the memory limit. **The template also keeps a deploy under a minute** — the
  Maven repository in a shared BuildKit cache, no `apt-get`, a `HEALTHCHECK` timed to Coolify's wait —
  so it is copied as it is, never rewritten by hand. → `references/deploy-coolify.md`

### Persistence

- **R9 — `Saveable` keeps nothing in RAM.** Every read hits SQLite and returns a fresh instance;
  every change needs `save()`; a contested record needs `Saveable.mutate(...)`; a field queried
  often needs an index. Getting this wrong loses writes silently, in production, with every unit
  test still passing. → `references/backend-persistence.md`
- **R10 — `Saveable` and `Route` are used only through `extends`.** Their constructors are
  `protected` on purpose. → `references/backend-persistence.md`, `references/backend-routes-html.md`

### Code

- **R38 — Java 25, stable features only.** Every project targets Java 25 (LTS) and uses records,
  sealed types, pattern matching and virtual threads where they pay; no `--enable-preview` and no
  incubator module without a justification the owner approved in `CLAUDE.md`. → `references/java-standard.md`
- **R11 — One structure, nothing duplicated, no idle layer.** `entities` → `services` → `routes`, pure
  `utils`, names fixed by role; the library first, then the project, then the JDK, and a new dependency
  only with a reason. A rule written twice is extracted; an abstraction that does not pay is not written.
- **R39 — Performance first, by design; micro-optimisation only with a measurement.** Indexed queries,
  no N+1, no avoidable I/O or per-request allocation, nothing slow inside a transaction, concurrency
  bounded — decided before the code is written, never at the cost of correctness. A screen that lists photos is built
  for hundreds of them from the start (`references/images.md`, photos on screen).
- **R40 — Production grade.** Refusals thrown as `HttpResponseException`, no `catch (Exception)` in a
  route, nothing swallowed; every `AutoCloseable` closed; no mutable state in routes or services — one
  instance serves every request; contracts explicit in the types (records, `Optional`, sealed outcomes).
- **R12 — Code in English; Javadoc only on the class.** Identifiers, comments and log lines in English,
  in every language the skill writes; Portuguese only in what the end user reads (R16). One Javadoc
  block per Java file, on its top-level type, ending in `@author Angatu Sistemas` — none on methods,
  fields, constructors or nested types. R11, R12 and R38–R40 → `references/java-standard.md`
- **R32 — Dead code and orphan files are removed, and the proof comes first.** A project carries no
  junk. But in this stack a live endpoint has **zero static references** — `Route` and `Saveable` are
  found by `org.reflections`, and every HTML file under `/public` is a live URL — so deleting by grep
  takes down working features. Three bands: **never** the database or `/data` (no `DROP`, no row
  deleted for tidiness, no user upload); **never silently** a route, entity, public page, migration or
  anything reached by reflection — prove it, list it, and wait for a yes; **same commit, no question**
  for what is provably dead and outside reflection: orphan `utils/`/`services/` classes, unused
  imports, commented-out code, and the agent's own `.bak` leftovers. One full sweep on first use,
  recorded in `CLAUDE.md`; after that, only what the task touches. JS and CSS stay under
  `frontend-build.md` — R32 does not loosen it. → `references/dead-code.md`

### Frontend and design

- **R13 — The design system covers every surface this skill renders.** Not only "the frontend":
  application screens, landing pages, login, error and blocked pages (404, 500, and the inline
  429/403 pages the rate limiter serves), e-mails, print and report and PDF templates, Open Graph
  covers, development preview pages, and any loose HTML handed over. All of them inherit the
  project's tokens, typography, spacing scale, components, Tailwind responsiveness, accessibility,
  reviewed PT-BR copy and the Angatu footer. **What they do not inherit** is the landing-page
  package — generative art, a Remotion hero and per-URL cover art stay landing requirements. A 404
  takes the palette and the footer; it does not take a hero video. Internal development surfaces
  follow the tokens but are exempt from SEO, Open Graph and the landing audit.
  → `references/paint.md`, `references/design-audit.md`
- **R35 — Nothing the skill renders may look machine-generated.** `landing-copy.md` already keeps the
  text from sounding it; this is the same duty for the layout. Out by default: the decorative rule or
  dash pinned to a label, gradient text, the violet→pink palette, blurred gradient blobs, emoji as
  icons, `backdrop-blur` as house style, the three-column feature default. The eyebrow label stays —
  what goes is the ornament bolted to it. The test is by eye, in the preview (R21): *could this be a
  screenshot of any other product?* What makes it specific is the client's material. A device the
  project's identity actually defines is not a tell — the question is never "is this decorative" but
  "did anyone decide this". → `references/anti-ai-design.md`
- **R14 — Tailwind is always local, never CDN.** Download the standalone binary, generate
  `public/styles/tailwind.css`, and commit the generated file — Coolify builds from the repository,
  not from your machine. → `references/frontend-build.md`
- **R15 — All responsiveness is Tailwind.** Breakpoints, grids, visibility, spacing, typography and
  order go through `sm: md: lg: xl: 2xl:`. A hand-written `@media (min-width: …)` outside `ds.css`
  is a violation. → `references/mobile-principles.md`, `references/desktop-principles.md`
- **R16 — Impeccable and plain Portuguese in every user-visible string. Mandatory on every project**
  (owner's rule, 2026-12-31). Accents, commas, agreement and meaning reviewed before commit — screens,
  toasts, errors, e-mails, messages and legal texts alike. And written for a lay reader: short
  sentences, everyday words, no technical term, no explanation said twice, nothing that does not help
  the person decide or act. Who does what, when and what it costs is said, and **every claim matches
  the code** — a deadline, a price or a "free" that the system does not honour is a defect. A general
  page never reads as if the product served only a few trades. Terms of use are rewritten this way too,
  without changing a clause. → `references/landing-copy.md` section 5
- **R17 — The Angatu Sistemas watermark is on every page and every e-mail, block pages included.**
  "Every page" has no exception for the ones nobody planned: the rate limiter's inline 429 and 403,
  404 and 500. A page a person actually reads carries the mark; the only surface without it is the
  bare `403` served to a DROP-listed netblock (R34), which renders nothing at all. The logo is an
  official file and is never redrawn. → `references/email-design.md`, `references/backend-server.md`
- **R18 — SOURCE readable, BUILD protects, DIST publishes.** The source stays semantic and
  debuggable from beginning to end, comments included. Minification, comment removal, obfuscation,
  every rename (class, custom property, global, `data-*`, file, folder) and asset hashing exist only
  in the build, writing into `dist/`. **The build never rewrites `src/`.** → `references/frontend-build.md`
- **R19 — Obfuscation applies strictly to script content**, preserving all image addresses, media assets, and SEO elements completely untouched. Obfuscation and scoped renaming (internal classes, script files, CSS custom properties) protect client-side application logic under proof, but **the obfuscator must ignore anything that harms SEO**. Image addresses, asset paths (`assets/**`, `images/**`, `img/**`, `media/**`, `icons/**`), media filenames, Open Graph covers, and semantic HTML markup are **never** obfuscated or renamed. Obfuscating only script content (`<script>`, `.js` files) is the advised and mandatory standard. `emails/**` is never transformed; `sw.js` and `vendor/**` are never obfuscated, renamed or stripped of comments; already-obfuscated legacy stays frozen in `vendor/`. → `references/frontend-build.md`
- **R20 — Obfuscation is not security, and never outranks anything.** Priority order, lower number
  wins every conflict: **1** correct behaviour · **2** real security · **3** accessibility ·
  **4** SEO · **5** compatibility · **6** performance · **7** maintainability · **8** obfuscation.
  **Anything that harms SEO must be strictly ignored by the obfuscator.** Image URLs, media assets, canonical tags, and structured metadata outrank obfuscation; a transformation that impairs search engine indexing, Google Images ranking, or image discoverability is never applied. → `references/frontend-build.md`
- **R21 — Preview every frontend on a running server, and look at it.** Nothing visual is finished
  until it has been rendered and inspected at desktop and mobile widths, and what was seen has been
  stated. Starting a server is not the verification; looking is.
  → `references/frontend-preview.md`
- **R30 — Presentational media and text are protected from casual copying.** Images and videos that are
  on the page as presentation block right-click saving and dragging; presentational text blocks copying.
  **Applied per element, never page-wide**, and bounded by R20: anything the visitor legitimately needs
  to copy stays copyable — phone, address, e-mail, PIX, order and tracking codes, and every form field.
  No page-wide `contextmenu` block, no intercepted keyboard shortcut, no devtools detection. This is
  deterrence, not protection: what actually protects media is a watermark plus a reduced public version
  with the original behind an authenticated route. **One exception, only for apps and only after the
  owner says yes (G7):** the app screens close zoom, text selection, copying and image saving for the
  whole screen, keeping free what is typed and what the person needs to take with them.
  → `references/content-protection.md`

### Video

- **R37 — A video is directed before it is coded, and done only once it has been watched and
  heard.** Any video that is not a landing hero starts from scratch, in its own folder that is kept
  (`~/Videos/Angatu/<cliente>-<peca>/`; delivery deletes only `node_modules`). G5 comes first: the
  URL is researched, only what it leaves open is asked; the Angatu mark (R17 is for pages), the
  narration and the script are asked every time. The Remotion Studio, on the newest Remotion, stays
  open in the browser pane while it is built. Nothing is built before the plan is approved, and the
  plan is data, never a frame number typed into a scene. No asset is invented, nothing is downloaded
  unasked. Done means the render matches the plan, measured and looked at in the review loop — "it
  compiled" and "it rendered once" are not done. **The review loop runs in the open Studio, never on
  full renders** (owner's rule, 2026-12-11): every iteration is looked at as frames of the live
  composition (browser pane, or stills rendered from one bundle), and the whole video is rendered
  only once the loop passes, for the master and the delivery → `references/video-review.md` section 1a. Its music, effects and generated voice fall under R47.
  → `references/video-production.md`; a short SaaS/brand motion ad may use the saas-animation engine, whose
  numbered storyboard is shown and approved before anything is built → `references/video-saas-animation.md`
  **In every motion video the real-world images come from Pinterest, and no frame is ever empty** — a photo, a real
  UI or an illustration is always on screen, storyboard included (`video-saas-animation.md` section 7).
- **R48 — A motion video animated in a drawing style is animated in Blender with blender-skills.**
  Cartoon, desenho, anime, cel-shaded or comic shots are built and rendered in Blender following
  <https://github.com/EL4CTEO/blender-skills> (installed in `~/.claude/skills`, `blender-core` first,
  `blender-stylized-npr` for the look, `blender-asset-qa` before any render counts); Remotion stays the
  editor and R37 the process. Missing Blender or skills are installed on this machine.
  → `references/video-cartoon-blender.md`
- **R52 — The motion-video tools stay current, and every update lands in this skill with commit and
  push.** (Owner's rule, 2026-12-25.) Before the first scene of any video work — new, revision, cartoon,
  saas-animation or landing hero — and whenever the owner asks, each tool the job uses is compared with
  its newest stable version (Remotion and its official skills first), updated without asking when it is
  already installed, and proven by its check. Whatever changed — a version, a renamed API, a new
  command, a pin and its reason — is written into `references/video-tools.md` and the module it affects,
  and the skill is committed and pushed to its `main` in the same session, without asking. A new tool, a
  paid plan or a new licence still needs the owner's yes. → `references/video-tools.md`

### 3D modelling

- **R50 — A 3D model from an image runs the tested pipeline, and the agent installs whatever it
  needs.** Image → Hunyuan3D Shape 2.1 → Hunyuan3D-Paint 2.1 (PBR) → Instant Meshes → Blender (bake,
  rig, clips) → GLB/FBX + viewer HTML, through `tools/modeling3d/` (`install_hunyuan3d.py`, then
  `run_pipeline.py`). Missing tools are installed without asking (owner's standing authorisation);
  TripoSR is retired. Section 6 of the reference is read before starting: fp32 on GTX 16, the VRAM
  spill, packed textures, kill by PID. Done = atlas, viewer and every clip looked at.
  → `references/modeling-3d.md`

### Audio

- **R47 — Mirli only when the owner asks for it; every audio file is verified by the audio-analyzer MCP.**
  (Owner's rule, 2026-12-05, replaces "all audio in Mirli".) Mirli (<https://github.com/mirli-ai/soundbox>)
  generates audio **only when the owner asks for Mirli by name**. Otherwise: motion-video effects come from the
  angatu-motion-sfx pack (R51); music comes from the owner's file or the CC0 library already on this machine
  (`~/Videos/Angatu/`, listed in its `CLAUDE.md`), never downloaded unasked; voice follows `video-voice.md`.
  Never audio written in code or a paid service the owner did not name. Whatever its source, every file is
  measured by the audio-analyzer before it enters a project; one format and rate per project; a real block is
  documented and the task is **not** done. → `references/audio-mirli.md`
- **R51 — Every sound effect of a motion video comes from the angatu-motion-sfx pack.** The pack lives in
  `~/tools/angatu-motion-sfx/sfx/` with `catalogo.md`; when it is missing it is imported, without asking,
  from the **private** repository <https://github.com/LuanVictorGit/angatu-motion-sfx> (`gh repo clone`).
  The repository never becomes public and its files never enter a public repository (Epidemic Sound,
  Pixabay and premium licences forbid redistribution). **Every visual effect on screen has its sound** — a pin
  that drops, a card that pops, an iris, a wipe, a check, a counter, a logo landing — cued from the page's
  `window.EVENTS` on the exact frame the change becomes visible, never by ear; a visual event without a sound
  is a defect in review. Music and voice stay under R47; the effects are still measured by the audio-analyzer;
  never Mirli for effects unless the owner asks. → `references/motion-sfx-pack.md`

### Proposals

- **R41 — A proposal is built from the owner's numbers and Angatu's published terms, never from
  invention, and done only once every page has been looked at.** Every orçamento is a PDF from
  `tools/proposal/`: a text-only cover, one idea per page in mockups with real photos (the client's,
  or free stock marked as illustrative, never drawn). G6 first: prices, scope, deadline and contract
  come from the owner, inclusions from angatusistemas.com.br, and every default or omission is said
  back. Client data never enters this repository. → `references/proposal.md`

### Security

- **R22 — The client is hostile.** Assume an intercepting proxy (Burp Suite) rewriting the request
  after the page built it. Prices and totals are recalculated server-side; every identifier is
  authorised against the session; role and tenant never come from the request; `hidden`, `disabled`
  and `readonly` fields carry no authority; browser validation is repeated on the server; the JSON
  body is never bound wholesale onto an entity. → `references/security.md`
- **R23 — Session and API security.** `HttpOnly` + `SameSite` cookie, `Secure` decided by
  environment, token never in a URL, authorization validated in the backend on every route, tenant
  filtered on every query. → `references/security.md`
- **R33 — A login screen built from scratch uses Google OAuth through AngatuCRM.** No password
  field, no local password hash. **Read <https://crm.angatusistemas.com.br/docs-google> first, every
  time** — that exact address: `/docs` does not link to it and `openapi.json` does not describe this
  flow. Ask Angatu first for the two things only they provide: a token with `google:login` and your
  registered `redirect_uri`. **Unreachable or changed contract → stop and tell the owner**; never
  invent it, never go straight to Google, never fall back to a password login. `state` is yours to
  verify, identity is `sub`, the session is the project's own (R23). An existing login stays (R18).
  → `references/auth-oauth.md`
- **R34 — Every project filters incoming traffic against the Spamhaus DROP list.** Mandatory,
  including on projects that never asked. Both families — `drop_v4.json` and `drop_v6.json`, ~1,900
  CIDRs of hijacked and criminal-controlled netblocks; IPv4-only is bypassed by any mobile client.
  **It fails open**: a list that cannot be fetched or parsed serves every request, the opposite of
  the anti-bot and deliberately so — unknown is not hostile. Held in memory and refreshed hourly through
  `Task`, which R25 permits because a blocklist is configuration, not content. The client address
  comes from the library's `IP` helper with the proxy hops configured; reading the socket address
  blocks nobody, and reading `X-Forwarded-For` directly lets the client choose. `/health`, loopback
  and private ranges are never blocked; a blocked address gets a bare `403`, never a rendered page.
  → `references/ip-blocklist.md`
- **R24 — A WebSocket route checks the session inside itself.** The upgrade request bypasses every
  filter the library installs — no input filter, no rate limit, no security headers. A `WS` route
  without a gate **raises no error**: it serves whoever arrives. One gate per project, check before
  registering, and a live channel is never the source of truth. → `references/websocket.md`
- **R25 — Never cache unless asked.** Content comes from the server on every request: no service
  worker storing screens, no long `Cache-Control`, no asset cache. Cache exists only when the client
  asks for it, and then it is deliberate, narrow and documented. → `references/cache.md`

### Integrations

- **R26 — Payments and AI go through the AngatuCRM API.** Never the provider directly, never a
  provider SDK, never this library's `MercadoPagoAPI` or `DeepSeek`. **This rule beats the integrations
  reference.** Sole exception: video narration via OpenRouter TTS (`video-voice.md`). Truth lives at
  <https://crm.angatusistemas.com.br/docs-ia>, <https://crm.angatusistemas.com.br/docs-pagamentos>. → `references/crm-payments-ai.md`
- **R49 — Google Ads work runs with Google's Ads skills loaded.** Reviewing or optimising a campaign,
  measuring conversions or putting the tag on a page starts with `npx -y skills add google/skills/skills/ads
  --agent=claude-code -y` (unused ones deleted) and `google-ads-api-account-diagnostics` read; without the
  Google Ads MCP Server its workflows run by hand in the Ads interface, never by probing the API. Broken
  measurement is fixed before bids or keywords: CSP with `pagead2.googlesyndication.com`, Consent Mode v2
  advanced, tag ids and labels in the Master. Budget is never raised unasked; bidding moves to
  conversions only with conversion data. → `references/google-ads.md`
- **R36 — WhatsApp goes through `AngatuWhatsappSDK`, and the link is given out loud.** Every
  WhatsApp feature — sending, receiving, a bot, a notifier, a broadcaster — uses the Java SDK at
  <https://github.com/LuanVictorGit/AngatuWhatsappSDK>. Never Baileys directly, never
  `whatsapp-web.js`, never a headless browser driving WhatsApp Web, never a Node service written
  beside the Java one. **Name the library and give that address** whenever the subject comes up,
  and **read the repository before coding** — the API is published there, not remembered. It
  rides on Baileys, which is unofficial: say once that automating a number risks it being
  banned, and use a disposable one while developing.
  **Baileys is always the newest, checked unasked (owner's rule, 2027-01-01).** Whenever a task
  touches WhatsApp, compare the newest `baileys` on npm with the one the SDK bundles. Behind → update
  **the SDK itself first** (its own repository: update, test, commit, push, confirm the JitPack
  build), then move the project to that commit — in the same task, without asking.
  → `references/whatsapp.md`
- **R27 — Sensitive public routes get the library's anti-bot, always and unasked (G4, owner's rule of
  2026-12-30).** Code sending, sign-in, sign-up, public forms, unauthenticated paid calls:
  `AntiBot.protect` before startup, `AntiBot.require` first in the route, the library's script on the
  page. SIM or paid routes carry the reference's default quotas, recorded in `CLAUDE.md` and said back.
  **The checkbox is visible before the person submits**, in the project's design system. Never
  Turnstile: a project on it is migrated when the task touches those routes. → `references/antibot.md`
- **R28 — Saving images? Ask for the compression strategy first (G2).** Storage is expensive and the
  choice changes how the result looks. Never decide alone. → `references/images.md`

### Testing

- **R29 — Test against the real server, never a fake one, and automate it.** Never
  `python -m http.server`, `npx serve`, Live Server or `file://` — outside the real server there is no
  session, no API, no page assembly and no security headers, so a screen that *looks* right hides the
  defects that matter. Three layers, not one: **services** in plain JUnit, **routes** against the real
  `AngatuLib` in-process, and **the packaged JAR on the JVM** (`java -jar`) as the gate before delivering
  — never the inner loop, never a local image (R8). **When (owner, 2026-12-30, over any reference):** a
  changed screen is looked at (R21); the JAR runs only before delivery or deploy. **Exceptions:** static
  `dist/` served as its `nginx.conf` does, and a standalone 3D viewer.
  → `references/route-testing.md`, `references/testing.md`

---

## 2. Gates — questions asked before code is written

A gate is not a suggestion. Stop, ask, wait for the answer, record it in `CLAUDE.md`, then write
code. Answering on the user's behalf is the failure this section exists to prevent.

| Gate | Fires when | Ask |
|---|---|---|
| **G1 — Landing** | a landing page, homepage or campaign page is requested | *"Does this landing have a backend, or is it a static site?"* Backend → the full Java stack. Static → Coolify Static with `nginx:alpine`, still through the build pipeline. **Not one line of code before the answer.** → `references/landing-intake.md` |
| **G2 — Images** | the project starts saving images | compression strategy (A/B/C/D), maximum upload size, accepted formats, thumbnail needed. Recorded in `CLAUDE.md`, asked once per project. → `references/images.md` |
| **G3 — Cache** | anything would store content | cache is never introduced on the agent's initiative. If it looks necessary, ask; the default is no cache. → `references/cache.md` |
| **G4 — Anti-bot (applied, never asked)** | a public route that sends a code or message, signs in, signs up, takes a form or spends money | **No question — the one exception in this table.** Apply R27 with the default quotas, record routes and quotas in `CLAUDE.md`, say them back; the privacy policy gets the anti-bot notice. → `references/antibot.md` |
| **G5 — Video** | any video that is not a landing hero — motion graphics, an explainer, an ad, a PHONK edit | Research the client's URL first (logo, palette, type, copy, services, WhatsApp, screens), then ask only what it leaves open, starting with the type — narration or music edit — and, for a music edit, *"É uma edição PHONK normal ou é um vídeo para um novo cliente da Angatu Sistemas?"*. Always the narration (generated, asking which voice of `video-voice.md`; a recording the user sends; or none) and the script (the agent plans it, or the user sends it). Always *"O vídeo leva a marca da Angatu Sistemas?"*, suggesting yes. Recorded in the video's `docs/BRIEFING.md`. **Not one scene before the answers and the approved plan.** → `references/video-briefing.md` |
| **G7 — App guard** | building or changing an **app** (installable PWA, TWA, logged-in application screens) — never a site or landing | *"Este é um aplicativo: travo zoom, cópia de texto e salvar imagem nas telas dele?"* **Asked every time, before deciding** — a yes given in another project, or before, does not carry over. No answer → nothing is locked and R30 applies as written. → `references/content-protection.md` section 8 |
| **G6 — Proposal** | an orçamento, a proposta or a quote for a client | Read the request first, then ask in one message only what it leaves open: the client's logo file, each item and its price (one-time or monthly), optional items, deadline, contract, and whether the photos are the client's or stock. Validity defaults to 15 days and the inclusions are read from angatusistemas.com.br; both are said back. **Not one page before the prices and the scope are known.** → `references/proposal.md` |

---

## 3. Making the skill stick to the project — CLAUDE.md (R1)

The body of a skill is the first thing a long session compacts away; a project's `CLAUDE.md` is
re-injected every session and survives, so the rules are anchored there.

**On the first use of this skill in any project, and at every session start when the project's copy
differs, write the block of `references/claude-md-block.md` into the project's `CLAUDE.md`** — read
that file and copy the block verbatim, markers included, followed by the Efficient Command Execution
module (R44).

---

## 4. Workflows

### 4.1 New project

1. If this is a landing page, answer G1 first. Sensitive public routes get the anti-bot from the start (R27), unasked.
2. `references/backend-server.md` — `pom.xml` for Java 25 on the newest library commit, `Main` with
   `new AngatuLib(host, port, true)`, proxy hops, rate limits. Every class follows `java-standard.md`.
3. `references/deploy-coolify.md` — `Dockerfile`, `.dockerignore`, `GET /health`, `/data` volume.
4. `references/backend-persistence.md` — entities, and indexes created at startup.
5. `references/backend-routes-html.md` — routes and the page shell.
6. `references/paint.md` — the whole frontend pipeline, plus R13 for every other surface.
7. `references/frontend-build.md` — the build, with obfuscation on by R19.
8. `references/testing.md` — the project checklist, run the JAR, then the `dist`.
9. Write the section 3 block and the command-execution module (R44) into `CLAUDE.md`, copy the
   obsidian-skills into `.claude/skills/` (R42), build the graph with its hooks and `graphify-out/` in
   `.gitignore` (R45), commit to `development`.

### 4.2 Landing page

**Ask G1 before anything else.** Then `references/landing-intake.md` for the chosen track, and from
there `landing-motion.md`, `landing-copy.md` and `landing-seo-og.md`. The static track adds
`references/static-site.md`.

### 4.3 Changing an existing frontend

Analyse before touching: never assume the project already follows this skill. Read
`references/frontend-build.md` for the 20-point audit, list the deviations, fix the relevant ones,
then make the change that was asked for. R19 means the build pipeline gets installed even if nobody
asked for it; R18 means the source is not rewritten to achieve that.

### 4.4 Before calling anything done

- R21: a changed screen was rendered on a running server and looked at, at desktop and mobile widths.
- `references/design-audit.md`: run it even when the user said they liked it.
- `references/testing.md`, before a delivery or deploy: the JAR runs, the routes answer, and the `dist`
  was tested too — minification defects never show up in the readable build.
- `references/java-standard.md` section 8: every Java change passes the review checklist.
- `CLAUDE.md` updated (R2), commit on `development` with no mention of AI (R3).
- R45: `graphify update .` ran after the last code change, so the graph matches what is delivered.
- R46: nothing the agent made for its own use is left on the machine — or the reply names what is, and why.
- An Android TWA release: section 6a of `references/android-twa.md` done in order before the first
  submission (domain resolving, `HEAD` routed, the `pm get-app-links` fingerprint served as a constant and
  `linked: true`), and the test matrix of section 9 passed on the Play-signed build — no frame of the first
  launch shows the address bar.
- A video is not a frontend: its list is the final checklist of `references/video-review.md` (R37).
- Any audio (R47): Mirli only if the owner asked, every file passed section 5 of `references/audio-mirli.md`, recorded.
- Motion video effects (R51): all from angatu-motion-sfx, every visual event has its sound on its frame, the stem measured.
- Motion video tools (R52): checked before the first scene; anything that changed is in `references/video-tools.md`, committed and pushed.
- A proposal is not a frontend either: its list is section 8 of `references/proposal.md` (R41).
- A 3D model (R50): section 5 of `references/modeling-3d.md` — atlas, viewer and every clip looked at.

---

## 5. Library index

One line each; the detail lives in the reference named in section 0.

**Core** — `AngatuLib` (startup), `JavalinAPI` (server, security headers, rate limiting),
`Dependencies` (classload guard), `Console` + `AnsiColor` (logging), `Env`, `GsonAPI`, `Password`,
`StringAPI`, `DataTime`, `Task`, `Request` / `Response` / `StatusCode`.
**Persistence** — `Saveable` (SQLite + Gson, no RAM cache), with `mutate`, `transaction`, `saveAll`,
`forEach`, `findPage`, `createIndex` and `query`.
**Web** — `Route` + `RouteType` (auto-discovered), `HtmlRouteAPI` (one page per file name),
`AssetsAPI`, `IP`.
**Integrations** — `EmailAPI`, `EmailFormatter`, `WebPushAPI` + `PushBootstrap`, `Bot` (Discord),
`BrowserAPI` (Playwright), `ImageAPI`, `QRCodeAPI`.
**Off-limits in client projects (R26)** — `MercadoPagoAPI` and `DeepSeek`: they exist for
AngatuCRM itself, the only place a provider credential lives.

**Separate artefact, same standard** — `AngatuWhatsappSDK` (R36), its own repository and its own
dependency. → `references/whatsapp.md`
