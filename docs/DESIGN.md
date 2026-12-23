# Design

**The world: a cutting mat.** Documents are cut into strips, sorted, marked with a highlighter and joined to an answer. The mat, the strips and the marker are not decoration: each one is a step the system really performs.

Working scenes with sample data: `docs/design/ask.html` and `docs/design/pipeline.html` (open them in a browser). Values live in `docs/design/tokens.css`; the frontend copies them.

## Colour
| Token | Value | Meaning |
|---|---|---|
| `--mat`, `--mat-deep`, `--mat-line` | `#175246` `#0f3d34` `#2b6a5c` | The work surface. Flat, with a 40 px grid |
| `--mat-ink`, `--mat-soft` | `#eef7f2` `#b9d8cc` | Text and lines on the mat |
| `--paper`, `--ink`, `--ink-soft` | `#fcfdfa` `#13201c` `#4b5a54` | Anything that is a document, answer or control |
| `--mark` | `#ffe14a` | **Only** "the system is looking here": active step, selected claim, highlighted evidence, focus |
| `--dense` / `--bm25` | `#b4d9f7` / `#ffbfcb` | Which search found a strip |
| `--ok` / `--weak` / `--bad` | `#0d6b41` `#8a5200` `#b3261e` | Supported, weak, unsupported. On paper only, always with the word |

One theme. The mat is the identity, so a second theme would weaken it.

## Type
- Display: **Anybody**, 800, width 125%. Page titles and the question. Used large and rarely.
- Body: **Atkinson Hyperlegible Next**, 17 px / 1.55.
- Mono: **IBM Plex Mono**. File names, pages, scores, code, SQL.
- Smallest size 13 px (12 px only for scores on phone strips). All three fonts are OFL and self-hosted.

## Space, shape, shadow
4 px steps: 4, 8, 12, 16, 24, 40, 64. Corners 2 to 3 px, like cut paper. Two hard shadows from one light, top left: `--lift1` for controls, `--lift2` for sheets. No blur, glass, gradients or glow.

## Motion
| Use | Duration | Curve |
|---|---|---|
| Feedback (hover, press) | 140 ms | `cubic-bezier(.2,.8,.2,1)` |
| State change | 320 ms | same |
| Strip travel in a main moment | 900 ms | `inOut(3)` |
| Page landing on the mat | 620 ms, 160 ms apart | `out(4)` |
| Claim-to-source line, then highlight | 480 ms, then 420 ms | `inOut(3)`, `out(2)` |

React layout springs (Motion): stiffness 420, damping 38. No bounce: paper does not bounce.

Rules
- Things travel; they do not fade in and out in place. A strip keeps its identity from page to answer.
- Main moments are one seekable timeline: play, pause, start over, scrub, and one button per step.
- Reduced motion: show the finished state, step buttons jump, and the same data is always available as a table.
- Nothing loops.
