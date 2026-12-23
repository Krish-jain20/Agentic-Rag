# Prompts for Claude Code

## 1. Start (paste this first)
```
Read CLAUDE.md and every file in docs/. Confirm you can see all files, including .claude/rules.

Build the whole project in one continuous run: BASE (B0 to B6), then all UPGRADES (U1 to U11), then the finish steps. Follow the order in docs/ROADMAP.md and stop only at the stops listed in CLAUDE.md.

First check that Docker, Python, Node.js and Git work, that GEMINI_API_KEY is set in .env (do not print it), and whether the Olist files are in data/raw/. Tell me what is missing. Then show me a short plan and start B0.

My Python level: [beginner / okay / strong]. My OS: [Windows / Mac / Linux]. RAM: [..] GB.
```

## 2. After I check the 40 questions
```
I checked the questions. Changes: [list them, or "none"]. Continue.
```

## 3. After the base works
```
The base looks good. Changes: [list them, or "none"]. Continue with the upgrades.
```

## 4. Continue after a stop, a usage limit or a new session
```
Read CLAUDE.md and docs/PROGRESS.md. Check git log and run the tests to confirm what really works. Then continue from the next unfinished step.
```

## 5. When something breaks
```
This fails: [paste the full error]. Expected: [what should happen]. Find and explain the root cause first. Do not hide the error or weaken the test.
```

## 6. Make a page better
```
Open /[page] and look at it at 375 and 1440 px, including the start, middle and end of its main animation. Compare it with docs/FRONTEND.md. Tell me the 5 weakest things about how it looks and moves, then fix them. Keep the truth rules.
```

## 6b. Remove the AI look
```
/unslop the /[page] page. Keep docs/DESIGN.md, the main animation and the truth rules.
```

## 7. Final check
```
Use a subagent with fresh context to review the project against CLAUDE.md and docs/ROADMAP.md. Look for steps marked done without proof, numbers without a results file, weak tests, security gaps and claims the code does not support. Show me the list, then fix the serious ones.
```

## 8. Learn it before interviews
```
Teach me this project from docs/LEARN.md, one step at a time: the data flow, the most important file and one trade-off. Then ask me interview questions one at a time and correct my answers.
```
