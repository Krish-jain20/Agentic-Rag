# Design

**The idea: the real pages move.** The site has one set of objects: the 112 passages of the 85 real document pages. They stand in a drawer, get cut, find their place by meaning, are pulled out by a question, prove the answer, and turn into test tiles. Nothing is a stand-in: pictures, cuts, map positions, ranks and marked lines all come from the documents and from saved runs.

The first design (green cutting mat, version B0b) was replaced after the owner saw BASE: the colours did not fit and the pages felt too still. The second one had the same motion in light blue, navy and orange with Schibsted Grotesk; the owner found that it looked machine-made. The third was wine and pink. The owner then picked this set, black, white and yellow, from twelve shown on the real pages. The earlier ones are in Git history.

## Colour
| Token | Value | Meaning |
|---|---|---|
| `desk`, `desk-deep` | `#f3f3f1` `#dadad6` | The ground. Almost white, so the paper still stands out |
| `ink`, `ink-soft` | `#171717` `#5b5b58` | Text |
| `night`, `night-up`, `night-soft` | `#161616` `#343434` `#bdbdb8` | Black. Where the machine works: agent path, search map, scores. Also main buttons |
| `paper`, `paper-shade`, `paper-edge` | `#ffffff` `#f5f5f3` `#dfdfdb` | Documents, answers, controls |
| `mark` | `#ffe04a` | A yellow highlighter. **Only** "the system is looking here": running step, found page, marked line, selected claim, counted result |
| `ok`, `weak`, `bad` | `#0b6b4f` `#8a4b00` `#cf3a1f` | Right, not enough evidence, wrong. Always with a word or a sign |

All text pairs reach a contrast of 4.5 or more. The canvas reads the same tokens, so the colours live only in `app/globals.css`.

## Type
Google Sans Flex for everything: round, open shapes. 500 for titles with tight spacing, 400 for text at 17 px, 600 for small labels. IBM Plex Mono only for code and file paths. Smallest size 13 px. Both are OFL and self-hosted.

## Shape
Corners: 16 px cards, 10 px controls, round navigation. Two soft shadows, near and far. No glass, glow or gradient.

## Motion
| Where | What moves | How |
|---|---|---|
| `/` | The drawer fills, a real run starts, then scrolling moves every passage from scene to scene. A blade moves down over the pages and opens each one where its passages are cut. By night for the search | One canvas. Scroll sets the target, each piece follows with its own small delay. The blade moves with time |
| `/ask` | A sheet of paper runs along the real agent path. A question with several parts first shows its plan, and the marker moves from part to part. Found pages rise in the drawer and land as a pile of named strips. When the answer arrives, the strips travel across and open into the real pages. The marker is pulled over the printed line, then a line joins claim and proof. In a calculation, each number flies from its printed place into the answer. For the order database, the query and its rows stand in the place of the pages, and the line ends at the marked value | Anime.js for path and lines, Motion for strips, pages and numbers |
| `/proof` | One segment per question fills. Tiles turn when the version changes and travel when the order changes | Motion |
| `/reliability` | A real run plays on its own clock: the marker pulls each bar while its step was running, and calls and tokens count up when a step ends. It can be paused, moved by hand and played at real speed. Every question is a bar that can be chosen. Below, the question is a sheet of paper that waits at the silent main model and then changes to the lane of the backup | Motion |
| `/pipeline` | Slips leave their real page, stand in two lists, meet, change places, fall out, and a line joins the proof to the answer. One moment places everything, so it can be played, stepped and moved by hand | Anime.js moves the moment |
| `/security` | A lamp moves over the page and the hidden order appears where it really stands. Then it falls off the page, or gets a red stamp | Motion |
| `/how-it-works` | The lines draw themselves. A sheet of paper takes the way of a question from part to part | Anime.js |
| Drawer | Pages near the pointer rise like cards under a finger, with the file name | Canvas |

- Feedback 150 ms, state changes about 300 ms, a flying page 850 ms. Curve `cubic-bezier(.22,.9,.24,1)`; springs without bounce.
- Things travel and keep their identity. They do not fade in on scroll.
- The strips and the blade come from the first design, whose movement the owner liked. The flying numbers are new.
- A number flies only when it is printed exactly once on its page. If it stands there twice, it simply appears.
- Nothing loops, except the ring on the step that is running now.
- Reduced motion: every scene jumps to its finished state. The first run does not start by itself.

## How the canvas works
A page seen without perspective is always a parallelogram, and a 2D canvas can draw a picture into any parallelogram. So 112 real pages turn in space without a 3D library. `lib/archive/layout.ts` is pure geometry (where each piece lies in each scene), `components/archive/archive.tsx` draws. The loop stops when nothing moves or the canvas is off the screen.

`make site-pages` prepares the pictures, the printed line positions and the map (t-SNE of the real vectors, so distances on the map are only a guide).
