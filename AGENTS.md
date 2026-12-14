# AGENTS.md

## Project
Creative-memory companion agent built on **Memanto**. It manages the memories of a creative worker's *other* agents and tools across a workflow that spans many apps. For each memory it decides:
- **Keep**: what is durable (brand rules, approved styles) and what is noise.
- **Conflict**: what contradicts an existing memory (e.g. a new easing curve against the motion spec).
- **Expire**: what is time-bound (campaign dates, draft feedback, superseded briefs).
- **Notify**: who needs to know (which agent, tool, or teammate).

**Goal:** explore a Memanto.ai use case in two levels.
1. **L1: solo.** One creative worker and their agents/tools.
2. **L2: team.** A multi-person team across one campaign lifecycle (marketing/ad): brief → concept → production → review → delivery.

**Media modes:** image, short-form video, logos, text content.
**Memory domains (non-exhaustive):** brand guidelines, tone of voice, visual style, color/typography, logo usage, motion (expressiveness, easing, transitions, timing), format/platform specs, approvals and feedback, asset provenance.

## Stack
- Python, managed with **uv** only. Don't use pip, poetry, or conda.
  - `uv sync` · `uv add <pkg>` · `uv run <cmd>` · `uv run pytest`
- **Memanto** (`uv add memanto`) is the memory layer. Run it as a CLI and a local REST server (`uv run memanto serve`, docs at `http://localhost:8000/docs`; reference at docs.memanto.ai/api). Reach Memanto only through that API, wrapped in one thin client module. Don't build a parallel memory store.
- Secrets (e.g. the Moorcheh API key) go in `.env`, which is git-ignored. Never commit them.

## Conventions
- Use **git**. Make small, atomic commits.
- Write commit messages to the **Conventional Commits 1.0** spec: `type(scope): summary`
  - types: `feat` `fix` `docs` `refactor` `test` `chore` `build` `ci` `perf`
  - scopes: `memory`, `conflict`, `expiry`, `notify`, `adapter-<tool>`, `team`
  - breaking change: `feat!:` or a `BREAKING CHANGE:` footer
- Each memory record carries: `domain`, `scope` (user / team / campaign / asset), `source` (tool + agent), `author`, `created`, `expires` (optional), `supersedes` (optional), and `confidence`. Never silently overwrite a memory: supersede it or flag a conflict.
- Tool integrations are adapters (ComfyUI, React Flow, Figma, video editor, Runway, Notion/Obsidian, Claude/Claude Code). Keep adapters thin. Policy (keep/conflict/expire/notify) lives in the core, never in an adapter.
- Build the simplest thing that proves the use case. Add no speculative abstractions; build L1 before L2.
- Every policy rule gets a test that uses a realistic creative fixture (e.g. a brand-guide conflict or an expired campaign brief).

## Layout (target)
```
src/creative_memory/   core: schema, policy, memanto client
src/creative_memory/adapters/   one module per tool
tests/                 pytest, fixtures in tests/fixtures/
```
