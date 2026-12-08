# ClaudeCode-Plugin

**[FR](README.fr.md)** | **[ES](README.es.md)** | **[DE](README.de.md)**

Ready-to-use Claude Code plugins: memory, code review, dev workflow, safety guards. Built from months of daily usage.

> Tracking external libraries, CVEs and more? Check out [LibTracker](https://app.libtracker.io/).

![Demo](assets/demo.gif)

## Install

```bash
/plugin marketplace add joey-barbier/ClaudeCode-Plugin
```

Then `/plugin` → **Discover** tab to browse, or install plugins individually below.

## Plugin catalog

| Plugin | What it does | Components |
|---|---|---|
| **[horka-mentor](#horka-mentor)** | Teaching AI for junior devs: assesses, teaches, builds step-by-step, tracks progress | 2 skills |
| **[horka-setup](#horka-setup)** | Personalized `CLAUDE.md` + architecture docs + design system extractor | 3 skills |
| **[horka-memory](#horka-memory)** | Persistent project memory across sessions, with per-task handoff between developers | 3 skills + hooks |
| **[horka-review](#horka-review)** | Antagonist + Tech Lead code review | agent + 2 skills + hook |
| **[horka-dev-workflow](#horka-dev-workflow)** | Dev methodology + git safety | agent + 2 skills + hook |
| **[horka-analytics](#horka-analytics)** | SaaS tracking / funnel expert | agent |
| **[horka-skill-eval](#horka-skill-eval)** | Skill quality auditor | skill |
| **[horka-agent-forge](#horka-agent-forge)** | Production-grade skill factory with enforced quality gates | skill |
| **[horka-project-index](#horka-project-index)** | Global project index: resolves generic commands to the right project/workspace | skill + script |
| **[horka-research-plan](#horka-research-plan)** | Right model and right effort for each agent role → multi-agent research that saves tokens and ends in a sourced action plan (doc-style page); code variant for a migration run by many agents (blind testers before implementers, integration branch green on a gate, separate validation threads); every run is a task graph on a live board with a token debrief per task and per model; checks that hold: the product run end to end before any push, old-vs-new differential tests, verdicts pinned to a commit | skill |
| **[horka-harness-audit](#horka-harness-audit)** | What actually holds your rules? A scan that edits nothing (rules, your own hooks run against risky commands that are never executed, CI, branch protection), then a 0-3 level on design, detection and enforcement, on one HTML page opened at the end | skill + scripts |
| **[horka-played](#horka-played)** | `/played` as in WoW: your Claude Code token usage per day, machine and model, with a shareable card and a story PNG | skill + scripts |

---

## Getting Started

### 1. Configure Claude — `horka-setup`

```bash
claude plugin install horka-setup
```

- `/horka-setup:horka-claude-setup` — interactive questionnaire → personalized `CLAUDE.md`
- `/horka-setup:horka-init-docs` — generates architecture docs from your codebase (ARCHITECTURE, CONVENTIONS, WORKFLOW_PATTERNS...)
- `/horka-setup:horka-ds-extractor` — extracts a frontend design system into comprehensive Markdown (tokens, components, layout, style guide)

### 2. Give Claude a memory — `horka-memory`

```bash
claude plugin install horka-memory
```

At session start, announces the project memory and, on a base branch, how many commits it is behind the code. `/horka-memory:horka-memory-restore` initializes a new project — scans your codebase and creates PROJECT_STATE, ARCHITECTURE, DECISIONS, NEXT_STEPS, COMMANDS files. On a task branch, `/horka-memory:horka-memory-save` keeps a task file (stopping point, next steps, how to verify) in `.claude/memory/in-progress/`, so another developer can take the work over from the repository alone. `/horka-memory:horka-memory-close` promotes what must last and removes the task file before the merge.

### 3. Pick tools below

Each plugin works standalone.

---

## horka-mentor

**Teaching AI for junior developers.** Accompanies you while you code instead of coding for you. Requires [Context7](https://github.com/upstash/context7) MCP server.

```bash
claude plugin install horka-mentor
```

| Component | Trigger | Does |
|---|---|---|
| `/horka-mentor:horka-mentor` | "mentor", "mentor learn", "mentor build" | Assesses understanding, teaches concepts, builds step-by-step. Two modes: learn (full Socratic) and build (code together — default) |
| `/horka-mentor:horka-mentor-quiz` | "mentor quiz", "teste-moi", "revision" | Spaced repetition quiz on covered topics (D+1, D+3, D+7, D+14, D+30) |
| Proactive mode | auto (when enabled) | Detects unknown foundational concepts in your requests — max 2 per session, skippable |

**Key features:** per-topic skill tracking (unknown/learning/understood/confident), anti-gaming (open questions only), security-critical topics get directive mode, cross-stack translation for devs learning a new stack.

---

## horka-review

**Complete code review toolkit.** Two-pass review: antagonist finds flaws first, then Tech Lead validates.

```bash
claude plugin install horka-review
```

| Component | Trigger | Does |
|---|---|---|
| `/horka-review:antagonist-reviewer` | "roast", "critique", "find flaws" | Ruthless flaw finder — zero compliments, outputs BLOCKED/WARNINGS/WASTE |
| `/horka-review:horka-review-changes` | "review changes", "code review" | Senior Tech Lead structured review in isolated context |
| `review-pr` agent | "review PR" / pre-push | Architecture + security + quality pass |
| Review guard hook | auto | Blocks push to default branch (except repos listed in `~/.claude/allow-push-default-branch`), enforces review order on feature branches |

**Review order:** Antagonist (find flaws) → Fix → Tech Lead (validate) → Push/PR

---

## horka-dev-workflow

**Structured dev methodology + git safety.**

```bash
claude plugin install horka-dev-workflow
```

| Component | Trigger | Does |
|---|---|---|
| `dev-methodology` agent | complex implementations | Coordinates multi-layer changes in dependency order |
| `/horka-dev-workflow:horka-git-new-feature` | command | Preps git: main → pull → delete merged → new `feature/` branch |
| `/horka-dev-workflow:horka-mvp-time-guardian` | command | Detects loops, proposes fastest working solution |
| Git safety hook | auto | Blocks force push, hard reset, checkout ., clean, branch -D |

---

## horka-analytics

**SaaS analytics expert.** Auto-activates on tracking / funnel / conversion topics. Designs what to measure, implementation, and dashboards.

```bash
claude plugin install horka-analytics
```

---

## horka-skill-eval

**Skill quality auditor** against Anthropic's official best practices.

```bash
claude plugin install horka-skill-eval
```

| Component | Trigger | Does |
|---|---|---|
| `/horka-skill-eval:horka-skill-evaluate` | command | Scores 5 categories /100, proposes fixes, re-evaluates before/after |

---

## horka-agent-forge

**Production-grade skill factory** with enforced quality gates. Mandates skill-creator + skill-evaluate — no bypass.

```bash
claude plugin install horka-agent-forge
```

| Component | Trigger | Does |
|---|---|---|
| `/horka-agent-forge:horka-agent-forge` | "create agent", "new skill", "forge skill", "build agent" | Full pipeline: draft (skill-creator) + A/B test + optimize (skill-evaluate) + 2nd A/B + validation |

**Prerequisites:** `skill-creator:skill-creator` and `horka-skill-eval:horka-skill-evaluate` must be installed. Hard gate — refuses to run without them.

**Flow:** Draft + A/B (>70% assertions) + Evaluate (>=80/100) + A/B retest (no regression) + Final report.

---

## horka-project-index

**Global index of your Claude Code projects** for the multi-project view (Agent View / "FleetView"). Resolves a generic command to the right folder — never by guessing.

```bash
claude plugin install horka-project-index
```

| Component | Trigger | Does |
|---|---|---|
| `horka-project-index` skill | "list my projects", "which project", "new project", "index projects", "do X" without naming a project | Resolves name/alias to path, finds which folder owns a skill/command, detects parent workspaces, creates + indexes new projects |

**How it works:** builds `projects-index.json` from the real `cwd` recorded in your Claude transcripts (never decodes ambiguous folder names like `dev-cc` vs `dev/cc`). Detects **workspaces** — parent folders with a `.claude/` — so a cross-cutting command like "write the changelog" lands on the folder that *owns* the skill/command, not a random subproject. Ambiguous target → it asks, never guesses.

**Requirements:** Python ≥ 3.7 and git on PATH. Honors `CLAUDE_CONFIG_DIR`. Works on macOS / Linux / WSL / Windows.

---

## horka-research-plan

**Right model, right effort, right moment, at every level.** Each sub-task goes to the cheapest tier that can do it (top tier judges, expert researches or codes, generalist validates and merges, cheapest does lookups), and every agent passes the rule to its own sub-agents. Two modes: **research**, which ends in a sourced action plan (one doc-style page, every figure with URL and date), and **code**, a migration or rewrite run by many agents (blind testers before implementers, integration branch green on a gate, separate validation threads).

**How the model and effort are chosen:** six yes/no questions give each task a route, a model, an effort and a check. The expert tier produces at medium effort, the check holds the quality (a gate, a peer, a reviewer one tier above, or you), and only a failed execution is relaunched one effort notch up. Each run appends routing traces; every few weeks, "calibre le routage" reports the first-pass and relaunch rates per route and proposes one change of default.

Every run is a **task graph on a live board** with a token debrief per task and per model. **[See the animated example board](https://raw.githack.com/joey-barbier/ClaudeCode-Plugin/main/plugins/horka-research-plan/examples/task-graph-demo.html)**. Verification follows the Claude Code team's practice: the product is run end to end before a push, migrations are diffed old vs new, verdicts are pinned to a commit, and after three red rounds the user decides.

```bash
claude plugin install horka-research-plan
```

| Component | Trigger | Does |
|---|---|---|
| `/horka-research-plan:horka-research-plan` | "full check and a plan", "sourced plan", "plan sourcé", "migre X vers Y avec plein d'agents", "lance plein d'agents", "quel modèle pour quelle tâche", "calibre le routage" | Sizes the run (short or full lane), writes the task graph, launches by the graph with model routing, validates through third parties, delivers the page or the green branch, then a retrospective rewrites a lessons file read by the next run |

**Three rules:** no number or behaviour from memory · no agent grades its own work · nothing created or scheduled without the user's go. Details: [plugin README](plugins/horka-research-plan/README.md).

---

## horka-played

**`/played` for Claude Code, as in World of Warcraft**: how many tokens you burned. Reads your local transcripts (30 days by default), merges your other machines, and opens a doc-style page.

```bash
claude plugin install horka-played
```

| Component | Trigger | Does |
|---|---|---|
| `/horka-played:played` | "/played", "how many tokens did I use", "combien de tokens j'ai consommé" | Totals, per day / machine / model, subagent share, record day, period picker (last day, 7 days, free range, −1/+1 day), shareable card and a 1080×1920 story PNG |

Read-only, no estimated number. Several machines: run it on each one and copy `~/.claude/played/<label>.json` to the machine you open the page on. Cloud sessions save their own usage at the end of each turn (claude.ai project threads, plugin hook) and are counted from the install on.

---

## horka-harness-audit

**What actually holds your rules?** An audit of how you develop with AI agents: for every rule and every check, is it held by a sentence, a script, a hook, CI or the platform.

```bash
claude plugin install horka-harness-audit
```

| Component | Trigger | Does |
|---|---|---|
| `/horka-harness-audit:horka-harness-audit` | "audit my harness", "do my guardrails hold", "what level am I", "audite mon harness" | Two or three questions, a scan of about 30 seconds that edits nothing, then one HTML page opened at the end: a 0-3 level on three axes (design, detection, enforcement), what holds, what does not, and the actions to take, cheapest first |

The scan tests your permission rules and runs your own PreToolUse hooks against a set of risky commands (the commands are never executed, but a hook that logs will log them; hooks defined by a scanned repository are not run), reads CI dependencies and, through `gh`, branch protection and merges on red. Details: [plugin README](plugins/horka-harness-audit/README.md).

---

## How plugins work

| Type | Behavior | Example |
|---|---|---|
| **Agents** | Autonomous — Claude activates when relevant | `review-pr` on "review PR" |
| **Skills** | Commands you type | `/horka-memory:horka-memory-restore` |
| **Hooks** | Silent background guards | Blocks `git push --force` |

## Questions?

Live on Twitch building with Claude Code. Ask questions, watch plugins in action, or suggest new ones.

**[twitch.tv/horka_tv](https://twitch.tv/horka_tv)**

## License

MIT — free to use, modify, and share.
