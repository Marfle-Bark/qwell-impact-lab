# Team setup

Team rules for people and every agent: [AGENTS.md](AGENTS.md). If your agent doesn't load
AGENTS.md on its own, start each session with "Read AGENTS.md and follow it."

## First-time setup (each teammate, on your own laptop, about 10 minutes)
1. Install uv if you haven't: `curl -LsSf https://astral.sh/uv/install.sh | sh`, then
   open a new Terminal window.
2. `gh repo clone Marfle-Bark/<repo-name> && cd <repo-name>`
3. `git switch <your-branch>` (josie, topher, or roadkill)
4. `uv sync && git config core.hooksPath .githooks` (installs packages and turns on the
   format check that runs before each commit)
5. `cp .env.example .env`, then paste your own key from the event's Console Organization
   into .env. Don't `export` it in your terminal.
6. `bash scripts/check_setup.sh`: every line should show a check mark. It confirms
   Claude Code will bill your Pro plan, the pack's data is intact, the mock API runs,
   and your key works.
7. `bash scripts/dev.sh` starts the mock API and the app. Ctrl+C stops both.
8. Start Claude Code in this folder with `claude`, signed in to your own Claude account.
   Run `/status` once and check it shows your Claude account, not an API key.

## Billing: Pro for Claude Code, the Organization for the app
- Claude Code and claude.ai chats run on your own Pro plan.
- The app's calls to Claude use the key in .env, which belongs to the event's Console
  Organization and its credits. Only the app reads .env; Claude Code never does.
- So: never `export ANTHROPIC_API_KEY` in your shell profile or terminal, and never run
  `ant auth login` on this laptop. If Claude Code says its login is expiring, run
  `/login` in Claude Code before going on.
- `.claude/settings.json` asks Claude Code to use claude.ai login only, and
  `bash scripts/check_setup.sh` warns if your terminal could switch it to the Organization.
