---
paths:
  - "backend/**/*.py"
---
# Backend rules
- Type hints everywhere. Pydantic models at every agent boundary.
- All LLM calls go through `backend/app/llm/`. Prompts live in files, not inline strings.
- Async for I/O. A timeout on every external call.
- Do not add an upgrade's feature early. Leave a small, clear place for it instead.
- Tests use a fake LLM.
