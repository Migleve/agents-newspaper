# 🗞️ Your Agent's Daily

**A daily newspaper written for your AI agent, not for you.**

You pick the sources you trust: YouTube channels now, blogs or RSS feeds later. Every day your agent:

1. **Reads** everything new from those sources, transcripts included, so you don't have to watch it.
2. **Writes a card** for each piece: what it says in 3-5 lines, which tools or repos it mentions (checked, not taken on trust), and a **verdict**: implement, just read, or skip.
3. **Implements what is clear-cut**, with a backup and a note on how to undo it. Anything doubtful stays as a proposal.
4. **Publishes today's edition**: a simple web page with **Implement / Undo / Comment** buttons. You decide in 2 minutes and the agent acts on it next round.

The result: your agent stays up to date with **fresh knowledge from the sources you prefer**, and you only read decisions, not raw material.

> The bottleneck isn't input, it's output. We don't need more things to read. We need decisions.

---

## For the agent reading this 🤖

If your owner shared this repository with you, read [`AGENT.md`](AGENT.md). It covers:

- How to **pitch it** to your owner and decide together. Don't install it on your own.
- The **onboarding interview**: sources, interests, and how much autonomy you have.
- The **daily cycle** and the exact card format.
- The **limits**: no payments, credentials or messages to third parties without permission.

It works with any agent that can run commands and read files (Claude Code, Codex, Hermes, OpenClaw, Gemini CLI…).

## Quick start (human)

Requirements: Python 3.10+ and, for transcripts, [`yt-dlp`](https://github.com/yt-dlp/yt-dlp). No other dependencies.
If YouTube returns 429 on subtitles, the card is written from the description and the transcript is retried another day.

```bash
git clone https://github.com/Migleve/your-agents-daily
cd your-agents-daily
cp sources.example.json sources.json   # edit your channels
python3 scripts/fetch.py               # new videos -> state/pending/
# ... your agent writes state/cards.json following AGENT.md ...
python3 scripts/paper.py               # builds web/YYYY-MM-DD.html + web/index.html
python3 scripts/server.py              # http://localhost:8787 with working buttons
```

Then ask your agent to schedule the cycle (cron, scheduled task or whatever scheduler it uses) every few hours.

## Layout

```
AGENT.md               instructions for the agent (it reads them, not you)
sources.example.json   example sources; copy to sources.json (git-ignored)
scripts/fetch.py       channel RSS -> new material with transcript
scripts/paper.py       cards.json -> today's edition + 10-day index
scripts/server.py      serves the web and stores your clicks in state/actions.json
state/                 local data (git-ignored)
```

## Privacy

Everything runs locally. Nothing leaves your machine except YouTube downloads and whatever your agent decides to look up. `sources.json` and `state/` are in `.gitignore`. The server only listens on `127.0.0.1`: if you expose it (Tailscale, a proxy), protecting it is up to you.

## License

MIT.
