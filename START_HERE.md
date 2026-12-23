# Start here

Do steps 1 to 5 before starting, so the run is not interrupted.

1. Make a new empty folder. Copy everything from this folder into it, **including the hidden `.claude` folder**.
   Mac: Cmd+Shift+. shows hidden files. Windows: View > Show > Hidden items.
2. Install Git, Docker Desktop (keep it running), Python 3.12 and Node.js (LTS).
3. Create a free Gemini key in Google AI Studio. Make a file named `.env` in the folder with this line: `GEMINI_API_KEY=your-key`. Never paste the key into a chat.
4. Download Olist from Kaggle (`olistbr/brazilian-ecommerce`) and put the CSV files in `data/raw/`.
5. In the folder run: `git init`, then `git add .`, then `git commit -m "Project brief"`. Then install unslop (third-party):
   `claude plugin install unslop --marketplace heydamir/unslop --scope local`
6. Open Claude Code there. Run `/context all` and check that `CLAUDE.md` is listed.
7. Paste prompt 1 from `PROMPTS.md`.

If it stops for any reason, use prompt 4. Every finished step is saved in Git.
