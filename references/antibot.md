# Anti-bot — the protection built into AngatuLibraries

> Covers R27 and gate **G4**. The anti-bot ships in the library (`br.com.angatusistemas.lib.antibot`):
> no external service, no keys, no third-party script. It replaces Cloudflare Turnstile, in new work
> and in existing projects (section 8).

---

## 1. When it applies

Every **public route that costs something or can be abused** is protected: sending an SMS or e-mail
code, password or magic-link sending, sign-in, sign-up, contact and quote forms, an unauthenticated
call that spends money (AI, payment link). Authenticated routes that cost nothing stay out.

**G4 — applied, never asked** (owner's rule, 2026-12-30). Every route above gets the anti-bot without
a question. The agent sets the quotas from the defaults below, records routes and quotas in
`CLAUDE.md` and states them when it reports the task; the owner changes a number whenever he wants.

| Route | Policy | Default quota |
|---|---|---|
| Code, password or magic-link sending (SMS, e-mail) | `sensitive()` | `perSubject(1, Duration.ofMinutes(5))` |
| Unauthenticated call that spends money (AI, payment link) | `sensitive()` | `perSubject(5, Duration.ofHours(1))` |
| Sign-in, sign-up, contact and quote forms | `sensitive()` | none |

A route that sends from a real phone number (R36, an SMS gateway on a phone's SIM) **always** carries
a per-destination quota. No daily limit by default (owner's decision, 17/12/2026); a total cap,
`.global(...)`, is added only when the owner gives the number. The proof of work only slows a script
down; quotas are what bound the volume.

## 2. Server

```java
// Main — BEFORE new AngatuLib(...)
AntiBot.protect("join-group");                                // a single button: invisible, escalates with risk
AntiBot.protect("contact", AntiBotPolicy.sensitive());        // a form: checkbox from the start
AntiBot.protect("send-sms", AntiBotPolicy.sensitive()         // checkbox from the start
        .perSubject(1, Duration.ofMinutes(5)));               // one code every 5 minutes per phone
new AngatuLib("0.0.0.0", 8080, true);
```

```java
// The protected route: require() is the first line, before any business rule.
String phone = Phones.normalise(body.phone());      // one spelling per number (E.164), or quotas are bypassed
AntiBot.require(ctx, "send-sms", phone);            // or AntiBot.require(ctx, "contact")
smsService.send(phone);
```

- `require` spends the proof and counts the quotas in one transaction. It throws `403`
  (`TOKEN_MISSING`, `TOKEN_INVALID`, `TOKEN_EXPIRED`, `TOKEN_ALREADY_USED`, `ACTION_MISMATCH`,
  `COOKIE_REQUIRED`) or `429` with `Retry-After` (`RATE_LIMITED`); the reason is in the
  `X-AntiBot-Reason` header. Never catch it.
- Validate the input **before** `require` when a bad value would waste a quota (an impossible phone
  number); validate authorisation and business rules after.
- A quota counts accepted proofs, not delivered messages. `global` sees only this application's
  database: a SIM shared by several systems also needs its ceiling at the gateway that sends.
- An action name is `a-z0-9_-`, up to 40. `protect` after the server started fails on purpose.

### The rate limiter in front of it

The library's per-IP limiter still runs on the protected route, and its punishment can block a mobile
carrier address shared by many people. For a route that many visitors reach and that the anti-bot
already covers **with quotas**, `JavalinAPI.addUnlimitedPath("/api/sms/send")` is acceptable; without
quotas, keep the limiter. The anti-bot's own `/antibot/*` routes are already outside it.

## 3. Frontend

The library serves its own script — nothing to copy, no build step, no CDN:

```html
<script src="/antibot/antibot.js" defer></script>
```

Three ways to use it:

```html
<!-- 1. A plain form post: the proof goes in a hidden antibotToken field -->
<form data-antibot="contact" method="post" action="/contact">…</form>
```

```js
// 2. fetch with the proof in the header; retries once if the proof itself was refused
AngatuAntiBot.fetch('send-sms', '/api/sms/send', {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ phone: phone })
}).then(function (response) { /* 200, 429, … */ }, function (error) { toast(error.message); });

// 3. Only the token (XHR, WebSocket handshake data): header X-AntiBot-Token or field antibotToken
AngatuAntiBot.token('send-sms').then(function (token) { … });
```

- **Visible before submit (owner's rule, 26/12/2026).** A form declares
  `AntiBotPolicy.sensitive()` and asks for the proof when it appears, not when it is submitted, so the
  checkbox sits above the submit button from the start: call `AngatuAntiBot.token(action, { box })`
  once the box is on screen, keep the token, and send it in `X-AntiBot-Token` on submit. The submit
  button stays enabled; submitting without the tick points to the checkbox. A proof lives 3 minutes
  and works once: when it expires or is spent, the box returns unticked and says so. While a box of an
  action waits for its tick, a second `token` or `fetch` for the same action queues behind it.
- **Mounting never steals focus.** The library focuses the checkbox as it mounts: keep the container
  `hidden` until the panel is inside it (`MutationObserver`), then show it.
- **It wears the project's design system (R13).** The library styles the panel inline, so the
  project's `.angatu-antibot` rules (surface, border, radius, type, focus ring, a target of at least
  48 px) need `!important`, plus `--antibot-accent`, `--antibot-bg`, `--antibot-fg`. Look at it at
  375 px and with enlarged text (R21).
- An action that is one button and not a form may stay `standard()`: the box then appears only when
  the server asks, in `<div data-antibot-box="action"></div>` if the page has one, else inside the
  form, else in a panel at the bottom of the screen.
- Every request that runs a protected route needs a **new** token: they are single use.
- The script runs on any browser with `Promise`; the work runs in a Web Worker, or on the page when
  the CSP forbids workers. A strict CSP needs `script-src 'self'` and `worker-src 'self'`.
- The page and the API share the **same origin**: the browser cookie is `SameSite=Lax`.
- Without JavaScript or cookies the route cannot be used; say so in a `<noscript>` next to the form.
- **Reserved names, never renamed by the build (R18, R19):** `data-antibot`, `data-antibot-box`,
  `AngatuAntiBot`, `.angatu-antibot`, `antibotToken`, `--antibot-*`, `X-AntiBot-Token`,
  `X-AntiBot-Reason`. The script comes from the library JAR, so renaming them on the project side
  breaks it silently.

## 4. How it decides (all on the server)

A stateless signed challenge, a SHA-256 proof of work, then a token bound to the action, to the
browser's cookie and to 3 minutes. Difficulty rises — more work, then the checkbox — with many proofs
from one address, a surge on the action (`surgeThreshold`), an automated browser or an instant answer
with no interaction. **No signal blocks anybody**; private addresses count for nobody.

## 5. Environment

| Variable | Default | When to set |
|---|---|---|
| `ANTIBOT_SECRET` | drawn once, kept in the project's database | several instances with different databases; 32+ characters |
| `ANTIBOT_COOKIE_SECURE` | `true` (except `localhost`) | `false` only to test from a phone over plain HTTP on the LAN |

Behind a proxy, declare it (`JavalinAPI.setTrustedProxyHops`), or every visitor looks like the proxy.

## 6. Privacy policy

No third party receives anything. The privacy page says:

> Para impedir o uso automatizado dos formulários, guardamos no seu navegador um cookie técnico de
> segurança e, no servidor, um código embaralhado derivado do seu endereço de internet, que não permite
> recuperá-lo e é apagado em cerca de uma hora. Os limites por telefone ou e-mail são contados também
> por códigos embaralhados, pelo tempo do próprio limite.

## 7. Testing (R29)

Test against the real server: success; the same token twice; a token of another action; the quota's
last call and the one after it; and the page at both widths. A route test solves the challenge the way
`AntiBotTest` in the library does.

## 8. Legacy: a project already on Turnstile

Migrate it, without asking, when the task touches its protected routes or forms: replace the widget,
the server check, the CSP entries (`challenges.cloudflare.com`) and the privacy notice in one commit,
and report the migration. It is not an unrequested sweep of other projects, and it never triggers a
deploy. Until the migrated version is deployed, keep `TURNSTILE_SITE_KEY`/`TURNSTILE_SECRET_KEY` in
the environment, so the version still running keeps its check. Never add Turnstile anywhere.
