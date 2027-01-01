# Running, testing and checklists

> Covers R29. Never deliver code that has not been compiled and run. For the visual half of this —
> rendering a frontend and actually looking at it (R21) — see `frontend-preview.md`.
>
> **Read `route-testing.md` first.** This file is the gate before delivery: the packaged JAR on the JVM,
> the review of the image files and the manual sweep. The loop you work in all day is the automated one — services in JUnit, routes
> against the real `AngatuLib` in-process, no packaging. Running `mvn package` after every edit is not
> what the rule asks for, and it is the slowest way to find the least.

---

## 1. The loop

1. **Compile:** `mvn package -DskipTests`. Fix compilation and Jetty errors immediately
   (`backend-server.md` for the Jetty alignment; `mvn dependency:tree -Dincludes=org.eclipse.jetty`
   when a `NoSuchMethodError` shows up).
2. **Start the server:** `java -jar target/<app>.jar`, or `mvn exec:java`. Confirm the banner: host,
   **HTTP mode**, environment, and `Javalin configurado`.
3. **Validate for real:** `curl` or `httpie` against the routes you created (`GET /health`,
   `POST /api/...`), open the HTML at `http://localhost:8080/<page>`, and read the `Console` output.
> **Running through `java -jar`, copying into `target/classes/public/` has no effect** — the classpath
> is the JAR itself. Changes to HTML/JS/CSS require another `mvn package`. Copying into
> `target/classes` only works when running through `mvn exec:java`.

4. **Test both modes when the project has a frontend build** (`frontend-build.md`). First the readable
   one, then the one that ships:

```bash
mvn package -DskipTests && java -jar target/<app>.jar                    # readable source
node tools/frontend-build.mjs --level=protected                          # builds the dist
mvn -Pfrontend-dist package -DskipTests && java -jar target/<app>.jar    # this is what ships
```

> A minification or obfuscation defect **does not appear** in the readable mode: that is exactly why
> the second test exists. Open the screens, check the console for errors, and test forms, API,
> WebSocket, PWA and service worker against the `dist`.

5. **Clean shutdown:** `AngatuLib` registers its own shutdown hook — it stops the server, drains
   `Task` and closes the database. The project's hook closes only what the project opened:
   `BrowserAPI.shutdown()`, `Bot.shutdown()`, the WhatsApp SDK's `close()`. Never `Task.shutdown()`
   there: it discards the queue the library's hook is waiting on.
6. Only call it done once the server starts with no exception and the routes answer with the expected
   status and body.

## 2. Docker runs only on Coolify (R8)

**No local Docker.** No agent runs `docker`, `docker compose` or any other container runtime on the
machine, and none starts or repairs Docker Desktop; only the owner's explicit request, in their own
message, lifts that for that one command in that task. Coolify builds and runs the image on every
deploy. Development and verification run on the JVM — `mvn exec:java` for the fast visual loop,
`java -jar` for the real artefact (`frontend-preview.md`).

The image is still checked, in three parts, none of them local:

1. **Static review** of `Dockerfile` and `.dockerignore` against the template (`deploy-coolify.md` 2
   and 3), whenever they change or what the image is made of changes: dependencies, startup, the
   frontend build stage.
2. **The application end to end on the host**: `mvn package` and `java -jar target/<app>.jar`, with
   `GET /health` answering 200 (`deploy-coolify.md` 8).
3. **The image itself** is proven only by a Coolify deploy the owner authorized: deployment status,
   a log summary, `GET /health` on the deployed domain. Without one, the delivery reports the image
   build as not verified. Never deploy only to collect that evidence.

The `Dockerfile` still exists in **every** project from day one (R8): it is how the project deploys,
and writing it at the end is how `PORT`, the volume and the healthcheck end up wrong under time
pressure.

## 3. Never start a *fake* server to test (R29)

The project is tested **through its own JAR**, served by `AngatuLib`. To "see the screen working", the
following are forbidden:

- `python -m http.server`, `npx serve`, `live-server`, the editor's Live Server extension, or any other
  static server;
- opening the HTML through `file://`;
- copying the frontend into another directory or server.

**Why:** the frontend depends on the real server to exist at all. Outside it there is no cookie
session, no API, no WebSocket, no `{content}` substitution by `HtmlRouteAPI`, no security headers, and
the content policy does not apply. A static server shows a screen that *looks* right and hides exactly
the defects that matter — that is how a script blocked inline by the security policy went unnoticed,
with the API answering perfectly and the whole interface dead in the browser.

```bash
mvn package -DskipTests && java -jar target/<app>.jar
# wait for the banner, then check http://localhost:8080/<page>
```

Stop the process when you are finished, instead of leaving it holding the port and the database.

**The one exception** is a static-only project (G1, `static-site.md`), which has no JAR at all. There,
a temporary server may serve `dist/` for preview and is shut down afterwards — but it has to be
`tools/preview.py`, which mirrors the project's `nginx.conf`, and not a generic file server. A server
that sends no CSP and no `try_files` recreates this very failure inside the static track
(`frontend-preview.md`). The exception is about not having a JAR — it never applies to a project that
has one.

**And it is not the answer to a slow build.** On a backend project, `mvn exec:java` plus copying into
`target/classes/public/` gives the fast visual loop with the real server underneath
(`frontend-preview.md` 1.3).

## 4. New-project checklist

- [ ] `Main` with `new AngatuLib(dominio, porta de PORT, true)` (HTTP; the TLS is Coolify's) +
      `setTrustedProxyHops(1)` + rate limits
- [ ] `Dockerfile` + `.dockerignore` at the root from day one, `EXPOSE`/`PORT` consistent — reviewed
      against the template, never built locally; the image proven only by an authorized deploy (R8)
- [ ] `GET /health` route (200) outside the rate limit, used by `HEALTHCHECK`
- [ ] `ANGATU_DB_PATH=/data/database.db` + `/data` volume configured in Coolify
- [ ] `public/styles/tailwind.css` **committed** (Coolify builds from the repository, not your machine)
- [ ] `Saveable` indexes created at startup for every queried field (R9)
- [ ] Saving images? Compression strategy **asked and recorded** in `CLAUDE.md` (G2)
- [ ] Public sensitive routes protected by the anti-bot, with the quotas recorded in `CLAUDE.md` (G4, R27), and the privacy notice
- [ ] Every protected form shows the checkbox before submission, styled by the project, checked at 375 px (R27)
- [ ] A login screen? Google OAuth through AngatuCRM, CRM docs read this session, no password stored;
      `state` verified, identity from the server, own cookie session, privacy policy updated (R33,
      `auth-oauth.md`)
- [ ] Entities + CRUD routes + list/form/print screens
- [ ] `index.html` shell + `styles/tailwind.css` (local, R14) + `styles/ds.css` + helpers
- [ ] `tailwind.config.js` + `tailwind.input.css` + `tools/tailwindcss[.exe]`, and
      `grep -r "cdn.tailwindcss"` empty
- [ ] Every frontend string reviewed: accents, commas, agreement (R16)
- [ ] Frontend source readable: no obfuscation, no random class or ID, no secret (R18)
- [ ] Build configured with obfuscation on (R19) and `dist/`/`build/` in `.gitignore`
- [ ] Post-build validation passing, and the dist tested through the JAR before publishing
- [ ] Every rendered surface on the design system, error and block pages included (R13)
- [ ] Presentational media and text protected per element; contact data and form fields still copyable (R30)
- [ ] `.env` + `.gitignore` (`database.db`, `.env`, `tools/tailwindcss*` when not committed)
- [ ] `CLAUDE.md` created, with the `AngatuLibrariesSkill` block (R1)
- [ ] graphify graph built (`/graphify .`), git hooks installed, `graphify-out/` in
      `.gitignore` and `.dockerignore` (R45)
- [ ] Angatu watermark on every page and e-mail — **the 429 and 403 block pages included** (R17),
      rendered through `JavalinAPI.setDenyPage`; the block page shows the real remaining time, is
      `noindex`, self-contained, and leaks no limit values (`backend-server.md` 6.2)
- [ ] No cache: `AssetsAPI` cache left off (the default), `Cache-Control: no-store` declared before
      `new AngatuLib` so it reaches static files too, a service worker that stores nothing (R25)
- [ ] Session cookie `HttpOnly` + `SameSite` + conditional `Secure`; token never in a URL (R23)
- [ ] Totals, stock and identifiers validated server-side; no mass assignment (R22)
- [ ] Pages outside the rate limit; API and login with their own
- [ ] Spamhaus DROP filter installed, v4 **and** v6, failing open, refreshed hourly; client address
      verified through the proxy, `/health` and private ranges excluded (R34, `ip-blocklist.md`)
- [ ] Charging money? Through the AngatuCRM API (R26), never `MercadoPagoAPI`
- [ ] A `WS` route? Session checked **inside** it before registering; 4401 agreed with the page; pings
      on; the channel pushes nothing the screen would not ask for (R24)
- [ ] AI? Through the AngatuCRM API (R26), never `DeepSeek`, never a provider key
- [ ] A landing page? G1 answered, and the landing pipeline applied (`landing-intake.md`)
- [ ] Rendered on a running server and looked at, desktop and mobile (R21)
- [ ] `mvn test` green: every R22 decision covered by a service test, every route with a success and
      a refusal case (R29, `route-testing.md`)
- [ ] No band-2 orphan left behind: the utilities, files and commented blocks this change orphaned are
      gone in the same commit, and band-1 candidates are listed rather than deleted (R32,
      `dead-code.md`)
- [ ] Nothing the task made for its own use is left on the machine: test databases, samples,
      downloads, test vaults (R46, `conventions.md` section 4)
- [ ] Detailed commit pushed to `development` (R3)
- [ ] History free of any AI trace — no `Co-Authored-By`, no `Generated with`, no 🤖, in commits,
      branch names and the pull request (R31). Checked with the grep in `conventions.md` **before**
      the push, never after

## 5. Traps that cost hours

- `.java` needs recompiling; HTML/JS copied into `target/classes/public/` only counts under
  `mvn exec:java`.
- `Saveable.query` always with `?`, never concatenation. The shutdown hook of the project closes
  only what the project opened (`BrowserAPI.shutdown()`, `Bot.shutdown()`); `AngatuLib` already drains
  `Task` and closes `Saveable`.
- **No cache in `Saveable`:** an object changed without `save()` changes nothing; `findById` returns a
  new instance each call; a contested record needs `Saveable.mutate(...)` (R9).
- **`findByField` with an enum scans the table:** only text, numbers and booleans become
  `json_extract` in SQL; pass `Role.ADMIN.name()`, not `Role.ADMIN`.
- **`mutate` returns `null` when the record does not exist** — and the change simply does not happen.
- **Port:** the one you pass is the one used; there is no redirect to 80 on localhost. Read it from
  `PORT`.
- **There is no HTTPS in Javalin** (R7): TLS belongs to Coolify, and `manageSsl = true` throws on
  startup.
- **A database with no volume disappears on deploy:** `/data` mounted plus `ANGATU_DB_PATH` (R8).
- **`isLocalhost()` comes from the environment** (`ANGATU_ENV`) or the host — check whoever depends on
  it (`Secure` cookie, development shortcuts).
- The default CSP is permissive — tighten it before `new AngatuLib(...)` in production.
- `RateLimitConfig` / `BlockInfo` are `final` — do not extend them.
- **Dead screen with the API answering perfectly:** the minifier renamed a top-level identifier and
  `UI` / `net` / `Auth` vanished. Classic scripts need `minifyIdentifiers: false` and
  `renameGlobals: false` (`frontend-build.md`).
- **Styling disappears after enabling `renameClasses`:** a class injected by Java (`{%nome_active}`)
  was renamed only in the CSS. The safety proof has to read `src/main/java/**`.
- **Responsiveness broken in the dist:** a Tailwind utility got caught by the renaming. Nothing that
  appears in `styles/tailwind.css` is renameable.
- **`mvn package` without the profile publishes the readable source** — the dist only enters the JAR
  with `-Pfrontend-dist`.
- **Old dist in production:** the build predates the last source change; check `sourceHash` in
  `dist/.build-info.json`.
- **`mvn package -DskipTests` skips the test suite** — that flag appears all over this skill for speed,
  and it is right when you want the artifact. It is wrong as the last command before delivering: finish
  with `mvn package` without the flag, which runs the suite once, or the suite you wrote is decoration
  (`route-testing.md`).
- **The suite takes many minutes:** look for `<reuseForks>false</reuseForks>` in the Surefire
  configuration — one JVM per test class. The whole suite shares one JVM (`route-testing.md` 3).
- **Pictures missing from a screen, 429 in the log (common):** a media route written as a `Route`
  (`/vaga-imagem/{id}`, a thumbnail, a cover, a download) is **not** a static file, so the limiter counts it even
  without any limit configured for it — a screen that loads many at once gets blank pictures, and each refusal counts
  towards the 24 h block. Call `JavalinAPI.addUnlimitedPath("/vaga-imagem/*")` (or give it a wide limit of its own)
  together with the route, and prove it with some sixty requests in a row (`backend-server.md` 6.1).
- **The suite trips the rate limiter:** it is the real one, so a login test looping 20 times starts
  getting 429. Correct behaviour, bad failure — decide it once in the harness (`route-testing.md` 3.2).
- **Jetty will not start on Windows: `SocketException: Invalid argument: connect`.** `TEMP` sits under a
  short 8.3 name (`C:\Users\NAME~1\...`) and NIO cannot open its Unix-domain socket there. Pass
  `-Djdk.net.unixdomain.tmpdir=<a long path>` to the JVM — Surefire already does (`route-testing.md` 3.1).
- **Tests writing into the development database:** `ANGATU_DB_PATH` must point under `target/` for the
  test JVM, through Surefire. Getting this wrong corrupts the data you were about to demo.
