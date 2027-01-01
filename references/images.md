# Images — ask for the compression strategy first

> Covers R28 and gate **G2**. The moment a project starts **saving images** (user upload, product
> photo, avatar, attachment, generated art), **stop and ask the developer which compression and
> optimisation strategy to use**, before writing any storage code. Storage is expensive and the choice
> changes how the result looks — it is not the agent's decision.

---

## 1. The question (G2)

Present the options with their effect, and recommend the first when there is no context:

| Option | Strategy | Typical effect | When it fits |
|---|---|---|---|
| **A** (recommended default) | JPEG quality 0.8, longest side 1600 px | 80–90% fewer bytes, no perceptible difference on screen | product photos, galleries, banners, avatars |
| **B** | Original preserved + derivatives (`thumb` 400 px, `web` 1200 px) | more space, full flexibility | when the original matters — documents, receipts, print artwork |
| **C** | Aggressive: JPEG quality 0.6, longest side 1024 px | biggest saving, visible loss in fine detail | large catalogues, many images per record, tight budget |
| **D** | No compression | no space saving at all | a legal or fidelity requirement — ask for the justification and record it |

Also ask, when it makes a difference: **maximum accepted upload size**, **accepted formats**, and
whether a **thumbnail** is needed for listings.

> **WebP is not free.** The `imageio-webp` dependency in the pom only **reads** WebP; to **write** it,
> the project needs an additional write dependency. Offer it as an extra option ("~30% smaller than
> JPEG at the same quality, needs a new dependency") instead of assuming it is available.

Record the choice in the project's `CLAUDE.md` (R2), in the `Decisões registradas` block. It applies to
every screen that follows, and the agent does not reopen the question for each new image.

## 2. How to implement it — the library already has this

```java
BufferedImage original = ImageAPI.bytesToImage(uploadBytes);
BufferedImage resized  = ImageAPI.resizeMaintainAspect(original, 1600, 1600);
ImageAPI.saveImageWithQuality(resized, "/data/uploads/" + id + ".jpg", 0.8f);

ImageAPI.createThumbnail(source, thumbnailTarget, 400, 400);
```

> **Careful:** `saveImageWithQuality` always writes **JPEG**, whatever the file extension says — use
> `.jpg` in the name. For PNG (transparency), use `ImageAPI.saveImage(...)`, which respects the
> extension but takes no quality parameter.

## 3. Where to store it

- **File on the volume, path in the database.** Write to `/data/uploads/...` (persistent on Coolify,
  `deploy-coolify.md`) and persist only the path or name on the `Saveable` entity.
- **Do not put image bytes inside SQLite.** `Saveable` serialises the whole object to JSON: a `byte[]`
  becomes a JSON array of numbers inside the `data` column — about 3.6 characters per byte — bloating
  the database and every read of that entity. The library's `Image` entity exists for small,
  occasional cases (an icon, a QR code) — not for a gallery. It is served by `GET /image?id=...` to
  **anyone who knows the id**, so never an image that needs a login.
- **Validate before writing, by content:** `ImageAPI.bytesToImage(bytes)` or
  `ImageAPI.extractToImageObject(id, bytes)` recognise PNG, JPEG, GIF, BMP, TIFF and WebP from the
  bytes and refuse everything else — SVG and HTML included, because an SVG served from the site's own
  origin runs script. They also refuse an image above 40 megapixels (a decompression bomb) before
  allocating it; `ImageAPI.setMaxPixels(n)` changes the ceiling. Add a maximum upload size of your own.
  Never trust the extension or the type the client claims (`security.md`).
- **Name by a generated ID**, never by the name the user sent.
- **Phone photos come out upright:** the JPEG EXIF orientation is applied on read. Do not rotate again
  after `readImage`.

## 4. Memory

Any path whose memory use grows with the input needs a ceiling. If the operation accepts N concurrent
requests of up to M bytes, the worst case is N×M and it has to fit in the heap. Refusing with a clear
message is the good outcome; accepting and running out of memory takes down everyone connected
(`deploy-coolify.md`).

## 5. Generated art is still an image

Open Graph covers, canvas exports and themed backgrounds follow the same storage rules: generated
locally, saved under `public/assets/`, never hotlinked from a stock photo site. The design side of that
lives in `paint.md` and `landing-seo-og.md`; the file handling lives here.

## Photos on screen: lists, boards and galleries (R39)

A list that looks fine with ten items stops a cheap phone with two hundred. Design for the long list from the start.

- **A photo is requested only when it is about to be seen.** Content behind a closed card, tab or modal is **built on
  first open**, picture included. `loading="lazy"` inside a hidden element is not the guarantee, and it saves nothing
  of the page that was built around it.
- **Create the `<img>` in this order:** `loading="lazy"`, `decoding="async"`, then `src`. Set after `src`, the
  attributes may arrive too late to hold the request.
- **Count decoded memory, not only bytes:** width x height x 4. A 1280x960 photo takes about 5 MB; 200 take about 1 GB.
- **A photo visible in the list itself** needs a thumbnail near its displayed size (ask, G2) and reserved space
  (`width`/`height` or `aspect-ratio`).
- **Draw long lists in blocks** (the newest few dozen, the rest on request). A button is predictable and reachable by
  keyboard; keep the scroll position and the focus when older items come in above.
- **A realtime update touches only what changed:** reuse the nodes by id, and turn a burst of events into one reload
  (a short quiet delay with a maximum wait). Rebuilding the whole list loses focus and open state and freezes the page.
- **Animate only what is near the screen**, never every item of the first load.
- **Do not reach for `content-visibility: auto`** without looking: it clips anything drawn outside the box, and its
  estimated heights break code that scrolls by offsets.
- **A photo that failed** is tried again when the person opens the item again.
- **The photo route does not share the API rate limit** (`testing.md` 5), and lifting the limit does not fix a page
  that asks for too many photos.
- **Prove it with at least 200 items** on a running server, at phone width: photo requests on opening (the target for
  closed items is zero), elements in the list, time of one update, and a second browser engine when there is one.

*Measured on a job board of 200 items:* building every closed card whole made 14,927 elements and 241 ms per update
(long tasks of 216 ms on a desktop); blocks of 30, details on first open and reused cards made 933 elements and 35 ms.
