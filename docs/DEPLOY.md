# Put it on the internet

One small server with Docker runs everything. The sandbox needs a real container with its own limits, so a platform that only runs functions is not enough for the backend.

**Not tried yet:** these steps were checked on a local machine with `make up`. Nobody has put this project on a public server so far.

## What you need
- A Linux server with 4 GB of memory and 20 GB of disk. All containers together used 1.1 GB while idle, and the images take about 8 GB.
- A domain name that points to the server.
- Docker, Git and make.

## Steps
1. Get the code: `git clone https://github.com/Krish-jain20/Agentic-Rag && cd Agentic-Rag`
2. `cp .env.example .env`, then fill in:
   - `GEMINI_API_KEY`
   - `SITE_TOKEN`: any long random text, for example from `openssl rand -hex 32`
   - `ORDERS_ADMIN_PASSWORD` and `ORDERS_READER_PASSWORD`: two more random texts. Set them before the first start, because the database keeps the first admin password.
3. `make up`, then `make ingest`.
4. Optional: put the Olist CSV files into `data/raw/` and run `make orders`. Its licence does not allow commercial use.
5. All ports are open to the server itself only. Put a web server with HTTPS in front of the website. With [Caddy](https://caddyserver.com), `/etc/caddy/Caddyfile` needs three lines:
   ```
   your-domain.example {
     reverse_proxy 127.0.0.1:3000
   }
   ```
6. Open only ports 22, 80 and 443 in the firewall. Never open 6333 (Qdrant) or 8000 (API).

## Check it
- Open the site and play a recorded example. This needs no key.
- Ask one new question.
- Run `make test-attacks` on the server.

## Costs and limits
- The free Gemini quota is small. The API allows 5 questions a minute and 30 a day for each visitor, and stops at `LLM_REQUESTS_PER_DAY` model calls. The recorded examples keep working after that.
- Google may use questions sent with a free key. The site tells visitors not to enter personal data.

## Update it
`git pull && make up`. Run `make ingest` again when documents changed.
