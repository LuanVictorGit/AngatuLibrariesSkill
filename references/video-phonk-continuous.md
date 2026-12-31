# The new-client edit — one continuous world (rule since 2026-12-30)

> **This is the language of every Angatu new-client edit (G5 type B2) from now on** (owner's rule,
> 2026-12-30), and of any B1 the owner wants "nesse estilo". It replaces the block structure and the scene
> cuts of the older "+1 cliente" reels. `video-phonk-recipe.md` still lends effects (bloom, sheen, glow
> pulse); where the two disagree, this file wins. The brief is `video-briefing.md`, the clock is
> `video-plan.md`, the loop is `video-review.md`.
>
> **Engine:** saas-animation (`video-saas-animation.md`): numbered storyboard approved first, one
> continuous 3D camera, sound after the picture.

---

## 1. What the reference does

Measured on a 19.4 s vertical ad the owner sent (30 fps): 94 % of frames change, mean frame-to-frame
change 10.4, about 100 BPM with a loose grid, a dense layer of effects, one stretch of fewer than ten
frames that reads as a cut in a whole piece.

| Trait | How it reads on screen |
|---|---|
| **One world** | A single stage (there, a board) under one camera. It never stops drifting, tilting, pushing in or pulling back. There are no scenes, only places in the same world |
| **The object becomes the next scene** | The camera dives into a profile picture, and the picture *is* the piece standing in the world |
| **A touch causes everything** | A visible pointer (a dark sphere acting as the finger) presses a button, and a ripple from that point wipes in the next screen |
| **The interface tells the story** | Chat bubbles are the dialogue; a notification pill at the top is the caption ("calling again", "blocked"). No separate subtitle layer |
| **Moves leave light** | A line of light draws each move; the threatened square turns red, the winning one green; rings expand on arrival |
| **Titles are rare** | Three big title moments in 19 s. Everything else is carried by the world |
| **Morph at the turn** | The piece flips into a stronger piece on the drop: the transformation is the pitch |
| **It loops** | The world folds back into the phone screen of the first frame, so the replay has no seam |

The reference's pieces, texts, music and theme are **not** copied: the grammar is.

---

## 2. The world comes from the client's sector

Before the storyboard, choose **one** stage and **one** hero object, and write both in the thesis. The
stage must hold the whole story; the hero object is what transforms.

| Sector | Stage | Hero object → what it becomes |
|---|---|---|
| Glazing | the workbench with the glass drawing | a hand-drawn measurement → the finished quote |
| Delivery, tracking | the city map | one lost pin → the live route |
| Food | the order rail of the kitchen | a paper ticket → the order on the screen |
| Salon, clinic | the week's agenda seen from above | a crossed-out slot → a confirmed booking |
| Any other | the surface where the client's work happens | the thing that used to get lost → the thing the system keeps |

---

## 3. Script — "+1 cliente", about 20 s

Times are a starting point; the real ones come from `music.ts`, and every change starts on a beat.
Texts in quotes are examples in PT-BR: the client's own words replace them.

| # | Time | What happens | How it becomes the next shot | Text on screen |
|---|---|---|---|---|
| 1 | 0–1.2 s | **Gancho.** The client's phone, tilted in 3D over the stage, buried in notifications ("99+"). This exact frame is also the last one | the pointer presses one notification; a ripple from it opens the chat | the client's name; the pain in three words |
| 2 | 1.2–4 s | **Dor.** Three chat bubbles, one per two beats: the customer's complaint, the client's honest answer, the turn | the camera dives into the avatar of the last bubble | "Cadê meu orçamento?" · "Tô fazendo à mão…" · "Chama a Angatu." |
| 3 | 4–5 s | **Entrada no mundo.** The avatar is the hero object standing on the stage; the pull-back reveals the whole world, with the old way scattered on it in red | the first team member steps onto the stage | none: the image carries it |
| 4 | 5–9.5 s | **Equipe, jogando.** Each person enters as a piece of the world (cut-out portrait standing on the stage, with depth and shadow), about 1.2 s each, the camera gliding from one to the next. Each makes **their move**: a line of light leaves them and builds what they delivered (design: the screen rises; development: code lights up and "BUILD SUCCESSFUL"; delivery: it reaches the client) | the last line of light ends at the client's logo: that is the partnership, no separate block | notification pill per person: "Fulano · design" |
| 5 | 9.5–14 s | **Produto.** On the same stage, the real screens rise from the places the lines drew. The pointer operates them: one UI event per beat, numbered steps; each red old-way object falls as its step replaces it | the hero object is left alone in the centre, the rings closing on it | pill per step: "① o cliente pede" |
| 6 | 14–15.5 s | **Virada (drop).** The hero object flips and becomes its new form (section 2), bloom on the beat, the light turns from red to green | the camera pulls back fast from the new form | one big title: the result in the client's words |
| 7 | 15.5–17.5 s | **Resultado.** The whole stage seen from above, every line of light connected; the team's pieces stay visible around it | the stage folds into a phone screen | "+1 CLIENTE SATISFEITO" · *cliente \| Angatu* |
| 8 | 17.5–20 s | **Chamada e laço.** Inside the phone, the WhatsApp card with the confirmed number and the Angatu mark, held about 1.5 s with the music; then the screen scrolls back into the first frame | loop to shot 1 | "Peça seu orçamento" · number · site |

**The team rules.** Only people with recorded permission, from `_marca/`; name and role exactly as
recorded; one person is one move, so the team explains what was built instead of interrupting the story
with a credits block. With more than three people, the extra ones arrive together in shot 7.

---

## 4. Rules

- **No scene cuts and no cross-dissolves.** Every change is a camera move, a morph, a ripple from a touch,
  or a dive into an object. Before building, the storyboard says in each row *what turns into what*.
- **One cause per change**, visible: the pointer, a line of light arriving, or the camera.
- **Something always moves**, the camera included; the only hold is the CTA card.
- **One event on every beat**; three big titles at most.
- **Every visual event has its sound** from angatu-motion-sfx (R51): tap, ripple, pill arriving, line
  drawing, ring, morph, title.
- **Measured before it is shown:** at least 80 % of frames changing (the command in
  `video-phonk-recipe.md`, section 1); at most three flashes in any second.
- **Never an empty frame**, and every screen, person, number and phrase is real (R35, R37).
- G5 and the storyboard approval stay: nothing is built before the owner says yes.

---
*Original source: a vertical chat-and-board ad sent by the owner on 2026-12-30 and read frame by frame (the file is not kept in this repository) · written and audited by Angatu Sistemas*
