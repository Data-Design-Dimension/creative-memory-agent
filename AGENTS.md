# AGENTS.md

<!-- MEMANTO-MANAGED-SECTION -->
<!-- memanto-template-version: 1.1.0 -->
## MEMANTO - Long-term memory

This project uses Memanto for long-term memory across sessions. You MUST actively evaluate whether to use the `memanto` MCP tools (`recall`, `remember`) or CLI commands (identifying yourself with `--source creative-memory-agent`) at every step.

### 1. WHEN TO RECALL (Search Context)
- **TASK INITIATION**: Starting a new feature, evaluating PR reviews, reviewing external code, or planning a refactor.
- **AMBIGUOUS REPAIR**: Facing a cryptic build failure, test failure, or environment bug.
- **UNSTATED PREFERENCE**: Choosing a library, pattern, or naming convention not explicitly specified.
- **EXPLICIT USER QUESTION**: The user asks to check memory, recall context, or asks "what did we decide?"

### 2. WHEN TO REMEMBER (Store Context)
- **PREFERENCE / INSTRUCTION**: The user states a code formatting style, library choice, or tool preference.
- **GOAL / COMMITMENT**: A target feature, roadmap deliverable, or sprint objective is established.
- **LEARNING / ERROR**: You extract a bug fix workaround, error post-mortem, or test failure insight.
- **DECISION / OBSERVATION**: You make an architectural decision, or record an API quirk / technical constraint.
- **FACT**: A key OS behavior, path layout, or tool version requirement is verified.

### 3. THE ABSTRACTION RULE (How to think about memory)
When you store a memory, ELEVATE IT TO A PRINCIPLE.
- **WRONG (Activity Log)**: "User told me to use functional components."
- **RIGHT (Universal Principle)**: "Exclusively use functional components for React UI."
Do not record the conversation. Record the universal rule.

### 4. THE DURABILITY TEST (What NOT to store)
Ask yourself: *"Will this generalized principle fundamentally change how I generate code for this user 3 months from now?"*
- **DO NOT STORE**: Step-by-step progress, routine bug fixes, UI tweaks, temporary code snippets, or literal chat summaries.

Just use the tools or commands; there's no need to mention memory checks in your text replies.

<!-- /MEMANTO-MANAGED-SECTION -->

<!-- MEMANTO-DYNAMIC-MEMORIES -->
<!-- /MEMANTO-DYNAMIC-MEMORIES -->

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
- **Memanto** is the memory layer; docs.memanto.ai is the primary reference. The backend is Memanto Cloud, set up once per machine with `uv tool install memanto` and `memanto login`.
  - Use the CLI (`memanto remember` / `recall` / `answer`) or the local REST server (`memanto serve` → `http://localhost:8000/api/v2/...`, docs at `/docs`). Requests go through a session token: activate the agent, then send `X-Session-Token`.
  - Reach Memanto only through that API, wrapped in one thin client module. Don't build a parallel memory store.
- **Secrets:** `memanto login` keeps the API key in `~/.memanto/.env`, outside the repo. Never copy the key into the repo, code, logs, or commits. Any project-level secrets go in a git-ignored `.env`. Check `memanto status` before debugging auth.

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
