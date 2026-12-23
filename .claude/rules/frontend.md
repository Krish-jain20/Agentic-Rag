---
paths:
  - "frontend/**"
---
# Frontend rules
- Read `docs/FRONTEND.md` and `docs/DESIGN.md` first.
- Each page has one main animated moment that shows real system data. Build it properly, not as a plain fade-in.
- No hard-coded metrics and no fake live steps. Load from results files, saved runs or backend events.
- Motion for React state and layout; Anime.js for timelines and SVG. Never both on one element.
- Use the design and motion tokens only. Restyle every borrowed component.
- Support reduced motion, keyboard and 375 px on every page.
- Do the "Check before calling a page done" list before saying a page is done.
