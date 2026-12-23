# Design

**The idea: the real pages move.** The site has one set of objects: the 112 passages of the 85 real document pages. They stand in a drawer, get cut, find their place by meaning, are pulled out by a question, prove the answer, and turn into test tiles. Nothing is a stand-in: pictures, cuts, map positions, ranks and marked lines all come from the documents and from saved runs.

The first design (green cutting mat, version B0b) was replaced after the owner saw BASE: the colours did not fit and the pages felt too still. It is in Git history.

## Colour
| Token | Value | Meaning |
|---|---|---|
| `desk`, `desk-deep` | `#cfdfec` `#bcd1e2` | The ground. Cool, so white paper is the brightest thing on the page |
| `ink`, `ink-soft` | `#10233c` `#40536a` | Text |
| `night`, `night-up`, `night-soft` | `#10233c` `#1c3556` `#b3c6da` | Where the machine works: agent path, search map, scores |
| `paper`, `paper-shade`, `paper-edge` | `#ffffff` `#edf3f8` `#cbd9e5` | Documents, answers, controls |
| `mark` | `#ffb224` | **Only** "the system is looking here": running step, found page, marked line, selected claim, counted result |
| `ok`, `weak`, `bad` | `#0b6b4f` `#8a4b00` `#bf2638` | Right, not enough evidence, wrong. Always with a word or a sign |

## Type
Schibsted Grotesk, a typeface made for a news publisher, for everything: 600 for titles with tight spacing, 400 for text at 17 px. IBM Plex Mono only for code and file paths. Smallest size 13 px. Both are OFL and self-hosted.

## Shape
Corners: 16 px cards, 10 px controls, round navigation. Two soft shadows, near and far. No glass, glow or gradient.

## Motion
| Where | What moves | How |
|---|---|---|
| `/` | The drawer fills, a real run starts, then scrolling moves every passage from scene to scene. By night for the search | One canvas. Scroll sets the target, each piece follows with its own small delay |
| `/ask` | A sheet of paper runs along the real agent path. Found pages rise in the drawer, fly out and land. The marker is pulled over the printed line, then a line joins claim and proof | Anime.js for path and lines, Motion for pages |
| `/proof` | One segment per question fills. Tiles turn when the version changes and travel when the order changes | Motion |
| Drawer | Pages near the pointer rise like cards under a finger, with the file name | Canvas |

- Feedback 150 ms, state changes about 300 ms, a flying page 850 ms. Curve `cubic-bezier(.22,.9,.24,1)`; springs without bounce.
- Things travel and keep their identity. They do not fade in on scroll.
- Nothing loops, except the ring on the step that is running now.
- Reduced motion: every scene jumps to its finished state. The first run does not start by itself.

## How the canvas works
A page seen without perspective is always a parallelogram, and a 2D canvas can draw a picture into any parallelogram. So 112 real pages turn in space without a 3D library. `lib/archive/layout.ts` is pure geometry (where each piece lies in each scene), `components/archive/archive.tsx` draws. The loop stops when nothing moves or the canvas is off the screen.

`make site-pages` prepares the pictures, the printed line positions and the map (t-SNE of the real vectors, so distances on the map are only a guide).
