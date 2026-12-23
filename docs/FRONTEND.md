# Website

The site is a main feature of this project, not a wrapper. It should feel alive and memorable, and make a recruiter want to click. An engineer should find real proof behind every moving part.

**The idea: you can watch the system think.** The big animations show what the RAG system really does, using real data from real runs. That is what makes it look unlike a template.

## Pages
| Route | What it shows | Main animated moment | Step |
|---|---|---|---|
| `/` | What it does, a real answer with its evidence, main results, links | A real recorded question plays through the system: question, agents, passages, cited answer. Restart and step controls | Finish |
| `/ask` | The product: chat, live agent steps, cited answer, evidence panel | The agent graph lights up as each real step runs. Selecting a claim draws a line to its source and highlights the passage | B6 |
| `/pipeline` | **How RAG works here, step by step, on a real question** | Pages split into chunks; BM25 and vector lists appear side by side; they merge; the reranker reorders them; weak passages drop out; the answer forms with citations. The visitor picks the question and steps or scrubs through | Finish |
| `/proof` | Benchmarks: every version, every test question, failures included | Bars and ranks move from base to final with a version switch. A grid of 40 tiles, one per question, flips to pass or fail; click for details | B6, grows with each upgrade |
| `/reliability` | Latency, tokens, calls, traces, fallback | A trace timeline that plays back. Fallback replay: main model fails, traffic moves to the backup | U6, U7 |
| `/security` | 8 attacks, before and after | Attack replay: the hidden instruction is revealed in the document, then shown getting through or being blocked | U8 |
| `/how-it-works` | Architecture, decisions, known limits | The architecture diagram draws itself; select a part to follow the data | Finish |

## Truth rules (animation never bends these)
- Metrics load from `evals/results/*.json`. Never typed into a component.
- Live steps come from real backend events. No fake "thinking" steps or invented progress.
- `/pipeline`, `/` and the replays use saved real runs, labelled "Recorded run" with the date.
- Charts start at zero, and moving bars end on the exact value. Counts such as 31/34 are always visible as text.
- Missing data shows "Not measured yet", styled well, never a placeholder number.
- Synthetic data is labelled. No fake testimonials, user counts or company logos.

So `/pipeline` and the traces work, save for each run: chunk text and page, dense rank, BM25 rank, merged rank, rerank score, grading decision, claim checks, and time per step. Start saving this in B3 and extend it with each upgrade.

## UI sources: use all of them
| Source | Role | Notes |
|---|---|---|
| [Kokonut UI](https://kokonutui.com/) | `/ask`: message box, loading states, tool calls, attachments; other small controls | Free library is MIT. No paid Pro components |
| [React Bits](https://www.reactbits.dev/) | Text reveals, one background per page at most, card and list interactions on `/`, `/proof`, `/security` | MIT + Commons Clause |
| [Motion](https://motion.dev/) | Default for React: layout changes, reordering lists, shared elements, page transitions, springs | Free `motion` package. **[Motion UI](https://motion.dev/ui) is paid**: study it for ideas; do not copy its code unless the owner buys it |
| [Anime.js](https://animejs.com/) | Timelines and SVG: `/pipeline`, `/how-it-works`, claim-to-source lines, replays | Do not animate the same element with Motion as well |
| [MotionSites](https://www.motionsites.ai/) | Layout and pacing ideas for `/` | Free templates only; adapt, never paste a whole page |
| [unslop](https://github.com/heydamir/unslop) | Audit of every page before it is called done | CC BY 4.0: credit Damir Sokolovsky (@heydamir) with a link in the README |

You may look at other free, open-source React libraries if something is missing. Check the licence and note it in `docs/DECISIONS.md`.

Setup, when the frontend starts:
```bash
npx shadcn@latest init
claude mcp add --transport http kokonutui https://kokonutui.com/mcp
npx shadcn@latest mcp init --client claude
npm i motion animejs
```
Add to `components.json`:
```json
{ "registries": {
  "@kokonutui": "https://kokonutui.com/r/{name}.json",
  "@react-bits": "https://reactbits.dev/r/{name}.json"
} }
```
Read each component's code before using it, and restyle it with our tokens so all sources look like one product.

## Design direction (B0b)
Make `/ask` and one `/pipeline` scene as working HTML in `docs/design/`, with sample data labelled as sample and **the key animation really moving**. Check `docs/design/references/` first. Save the result in `docs/DESIGN.md`: colours, fonts, spacing, shadows and motion (durations, easings, springs).

- Choose a clear visual world from the subject: documents, evidence, marking up, connecting sources. Not a generic "AI" look.
- Expressive display font, very readable body font, a monospace for code and SQL.
- Strong contrast in scale: a few large bold moments, with calm space around them.
- Colour carries meaning: supported, weak, unsupported, plus one accent for the active step.
- Real product visuals (pages, highlights, graphs, ranks) instead of stock 3D blobs.

Avoid: purple or blue gradients, glows everywhere, glass cards, emoji icons, three identical feature cards, vague slogans, fade-up on every section.

## Motion system
Every page feels alive, on three levels:
1. **One main moment per page**, listed in the table above. Spend most of the effort here.
2. **Data and state:** lists reorder, charts change, panels expand, elements travel between views.
3. **Small feedback:** hover, press, focus, copy, loading.

Timing: feedback 100 to 200 ms; state changes 200 to 400 ms; main moments may be longer but can always be paused, skipped and replayed. Nothing blocks reading or typing. No endless looping next to text.

## Quality
- Smooth on a normal laptop and phone: animate transform and opacity; lazy-load heavy scenes; pause them off-screen
- `prefers-reduced-motion`: every main moment has a clear still version with the same information
- Works at 375 px and with a keyboard; visible focus; WCAG AA contrast
- Designed loading, empty, error, "not enough evidence" and "limit reached" states
- Light and dark themes only if both are done well; otherwise one
- Lighthouse on `/` and `/proof`: 85+ performance, 95+ accessibility

## Check before calling a page done
1. Screenshots at 375 and 1440 px. For the main moment, capture the start, middle and end frames, and look at them.
2. Click every control. No console errors.
3. Numbers match the results file.
4. Run `/unslop` on it and fix what it finds without removing the main moment.
5. Ask: would a visitor remember one thing about this page? If not, improve the main moment.

## Public demo
About 8 example questions with recorded answers, so the site works when the free API limit is used up. Live questions are rate-limited, with a clear message and a note not to enter personal data.
