# horka-research-plan

**Right model, right effort, right moment, at every level.** By default every subagent inherits the session's model, so a ten-agent run on the top model pays top price for work that is mostly opening pages and counting. This skill gives each sub-task a route from six yes/no questions (is only the conclusion kept, is it mechanical, do tests judge it, is the brief closed, would an error cost a wrong decision, is it long), and every agent passes the same rule to its own sub-agents:

| Tier | Does | Starts at |
|---|---|---|
| Top | Reviews what has no mechanical check; takes over what the expert tier failed at xhigh. Never the first choice to produce | Fable, medium (high for the last gate) |
| Expert | Produces: research, specs, tests, code, mock-ups | Opus, medium |
| Generalist | Checked mechanical work: validates URLs, merges, reruns a gate, counts | Sonnet, medium |
| Cheapest | Wide lookups whose conclusion is all you keep | Haiku (`Explore`), low |

**Medium first, and the check holds the quality.** No production task runs without a check (a gate, a peer, a reviewer one tier above, or you). A result that misses what the brief said is relaunched one effort notch up; a result that missed because the brief was incomplete is relaunched at the same level with the brief fixed. The defaults come from Anthropic's published cost-per-task figures (sources and dates in `references/model-routing.md`).

## How a model and an effort are chosen

Before the run starts, every task of the graph answers six questions with yes or no:

| | Question |
|---|---|
| C | Is only the conclusion kept? |
| M | Is it mechanical, with a check that judges the whole result? |
| T | Do tests or a gate the producer did not write judge the deliverable? |
| B | Is the brief closed (deliverable, format, acceptance criteria written)? |
| E | Would an undetected error cost a wrong decision, not just a rerun? |
| L | Will it run over 30 minutes or past one context? |

The first route that matches gives the model, the effort and who checks:

| Route | When | Model · effort | Checked by |
|---|---|---|---|
| R1 lookup | C | Haiku · low | the parent, when exactness matters |
| R2 mechanical | M | Sonnet · medium | the check itself |
| R3 judged by tests | T | Opus · medium | the tests or the gate |
| R4 closed brief | B, no T | Opus · medium | you if it is judged by eye, else a peer agent |
| R5 open judgement | neither | Opus · medium | a peer agent |
| R6 reviewer | the task checks another task | the producer's tier, or one tier above when an error would cost a wrong decision | — |

One effort notch is added for E (when the check is not mechanical) and one for L, up to xhigh. `max` is never a default.

**Example.** "HTML mock-up of the site on the art direction, three themes, named proposals": the brief is closed, no test can judge it, you judge it by eye. That is R4: Opus at medium, checked by you. Not Opus at high, and not Fable.

**When the result is not good enough**, the remarks are sorted before anything is relaunched:

| What came back | What happens |
|---|---|
| One or two pointed remarks | Fixed in the same agent |
| The brief lacked a fact, or you changed your mind | Brief fixed, fresh agent, same model and effort |
| Three execution remarks or more, or one that undoes the structure | Fresh agent, one effort notch up |
| Still failing at xhigh | One tier up |

Raising the effort fixes an execution, never a brief. Starting at medium and relaunching at high stays cheaper than starting at high while fewer than about a quarter of the tasks are relaunched; the traces below tell you when that stops being true.

An agent never launches a tier above its own. Delegation is a direct `claude -p` call (`scripts/ask.sh`) when the agent has a shell, or one `ASK PARENT` line otherwise.

**Two modes:**

- **Research**: multi-agent research that ends in a **sourced action plan**, one doc-style HTML page where every figure has a URL, a date and a status.
- **Code**: a migration or rewrite run by many agents. Blind testers write the specs before the implementers, each agent has its own worktree, the integration branch must be green on a gate, and separate threads validate it.

**Two lanes:** short (2 or 3 agents, one antagonist pass, the report in the thread) for a question about your own systems, full for market research or a multi-target migration.

## See it run

**[Example board, animated](https://raw.githack.com/joey-barbier/ClaudeCode-Plugin/main/plugins/horka-research-plan/examples/task-graph-demo.html)** (`examples/task-graph-demo.html`, open it locally if the link is blocked). A fictional project: 45 tasks, 5 agents at most, reviews that come back BLOCKED, a decision you click for the user, a machine cut, the debrief per model, and a comparison of one-by-one vs waves vs graph.

## What's included

| Component | Role |
|---|---|
| `/horka-research-plan:horka-research-plan` | Triggers on "full check and a plan", "plan sourcé", "migre X vers Y avec plein d'agents", "lance plein d'agents", "quel modèle pour quelle tâche". Orchestrates the run. |
| `references/model-routing.md` | The four tiers, the decision graph (routes R1 to R6), the check every task needs, when to relaunch higher, the figures behind the defaults, the pass-down line, when delegating loses |
| `references/calibration.md` + `scripts/trace.py` | Routing traces of every run and the review that turns them into one change of default |
| `references/task-graph.md` + `scripts/board/` | The task graph every run follows (`graph.json`, `set.py`) and the board (`build.py` → `board.html`) |
| `references/code-variant.md` | Code mode: waves S/T/I/R/V/M, gates, differential harness, deliverable |
| `references/briefs.md` | Brief templates per role, with the short report format |
| `references/schemas.md` · `workflow-skeleton.md` · `page-structure.md` | JSON schemas, `Workflow` scripts, the doc-style page |
| `references/retrospective.md` | Scorecard, lessons file, one experiment per run |
| `scripts/ask.sh` | Direct call to a cheaper model, read-only tools, logged on the board |
| `examples/task-graph-demo.html` | The animated example board above |

## The task graph and the board

Every run, short or full, is a task graph. A task starts as soon as what it reads is done. A blocked task blocks only its descendants. A decision waiting on the user is a node of its own. `scripts/board/set.py` updates a task, prints what can start now and rebuilds `board.html`: the graph coloured by status, then the consumption debrief read from the transcripts (tokens per task and per model, cache reads, direct calls, wall time vs cumulated agent time, parallelism factor). On the page, a click on a task opens its detail (note, agents, tokens, the whole chain of tasks that led to it with the direct ones marked, what depends on it and on demand its whole descent, each one a link) and fades the rest; the graph zooms, pans and goes full screen, and a sticky contents bar reaches every part, from what waits for the user to tokens per model. The board replaces progress messages and feeds the scorecard.

## Verification

Based on [how the Claude Code team verifies agent work](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/):

- **Run the real thing.** Before any push, the product runs end to end (a real job, a browser, a simulator, an API harness) and the trace is pasted. Research mode's equivalent: a validator opens every URL.
- **Migrations compare old and new** on the same inputs; any difference is a bug unless it is on the approved-differences list the user signed. Pure engines get property tests.
- **Checks stay out of reach of the change.** Verdicts name the commit SHA, rules are read from the base branch, and a script checks that no spec assertion moved.
- **Three red rounds, then the user decides.** A flaky test is never retried to green.
- **One reviewer made better, not more reviewers stacked.** Every point has a severity: blocking, minor or pre-existing. A new gate starts in observe mode.

## Research waves

```
0  Lessons file · reality check in three states (prod / develop / open PRs) · dated point zero
1  Personas (buyer, impacted third party) + real-demand probe        ← before any research
2  Researchers, one brief per action type
3  Dedup in code
4  Validators (a different agent per researcher) open every URL
5  Antagonist critic: 8–12 actions, 90-day sequence, two decision gates
6  Feasibility of every assumed flow + completeness
7  Retrospective
```

Code mode replaces them with S (probes, decision records) → T (blind testers, differential harness) → I (implementers) → R (reconciliation) → V (validation threads) → M (mechanical steps).

## Three rules

1. No number (or behaviour) from memory: URL opened, date, status; in code, `file:line` of the reference.
2. No agent grades its own work.
3. Nothing is created or scheduled; in code, branches yes, a push only on the user's go.

## Self-improvement loop

The orchestrator writes the facts (scorecard from the board), a separate agent writes the judgement (at most five lessons, a verdict on the previous experiment, one experiment for the next run), and the orchestrator rewrites `research-plan-lessons.md`. Lessons are rules with a trigger, a check and an origin: a rule enters after two occurrences, applies only when its trigger matches, and is dropped when it stops firing. Reviewers are measured on what they found, missed and flagged wrongly.

## Calibration from your own runs

The defaults above come from benchmarks, not from your work. So the skill measures itself.

Every run appends one line per task to `~/.claude/research-plan-traces.jsonl`: the route, the model and effort planned, the check, remarks fixed in place, relaunches and their cause (brief or execution), tokens. Every few weeks, ask "calibre le routage" (or run `scripts/trace.py report <traces> --weeks 4`): per route you get the first-pass rate, the relaunch rates and the tokens per accepted task, with a flag. 25 % or more relaunched for execution: the route starts too low. Never relaunched over three runs: try one notch lower on one or two tasks. One change per review, written in the calibration log of `references/model-routing.md`.

| Flag in the report | Meaning | What you change |
|---|---|---|
| UNDER-CALIBRATED | 25 % or more of a route's tasks were relaunched for execution | That route starts one effort notch higher |
| BRIEF | 25 % or more were relaunched because the brief was incomplete | The brief template of that role, not the routing |
| DOWN-SWEEP | No execution relaunch over three runs or more | Nothing yet: the next run replays one or two tasks one notch lower |
| not enough tasks | Under 8 accepted tasks on the route | Nothing; widen the window |

The skill never rewrites its own defaults: it shows the table and proposes one change, you apply it in this repository.

## Requirements

- `Agent` tool (or `Workflow`), `WebFetch` / `WebSearch` for research mode.
- A shell with `claude` for direct delegation; otherwise the `ASK PARENT` relay.
- Optional: `horka-review:antagonist-reviewer` for the critic's voice, a project `doc-style` skill for the page.

## Install

```bash
claude plugin install horka-research-plan
```
