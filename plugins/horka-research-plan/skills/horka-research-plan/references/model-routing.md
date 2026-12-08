# Model routing — for any task, at every level

This rule is not tied to research or migration. It applies to any work split across agents, and it is **recursive**: the orchestrator launches agents with it, every agent it launches applies it to its own sub-agents, and so on down. Nothing in the harness picks a model for a sub-agent: a sub-agent inherits its parent's model unless the launch says otherwise. So the rule travels in the brief, or it does not travel at all.

Routing is a **graph with yes/no questions**, not a feeling. Every node of `graph.json` gets a `route`, a `model`, an `effort` and a `check` from the sections below, and the run leaves a trace of how each choice held (`references/calibration.md`). Defaults change only on those traces.

## The tiers

| Tier | Example (today) | Use for | Starting effort |
|---|---|---|---|
| Top | Fable 5.2 | Reviewing what has no mechanical check and whose error costs a wrong decision (critic, retrospective judge); taking over a node the expert tier failed at xhigh. **Never the first choice to produce.** | medium (high for the final gate of a run) |
| Expert | Opus 5.5 | Producing anything that needs judgement: research with long tool sequences, writing or porting code, tests from a reference, architecture decisions, a mock-up, reconciliation | medium |
| Generalist | Sonnet 5.5 | Mechanical work that a check judges whole: open and compare, count, merge a branch and rerun a gate, "is it green?", format a report, update a board, validate URLs | medium |
| Cheapest | Haiku 5.5 (the `Explore` agent type) | Lookups whose conclusion is all that matters: where is X used, inventory of a folder, which files mention Y, first triage of a log | low |

Names change; the four tiers do not. Write the tier, not the model name, in briefs when you can. The orchestrator runs on the session's model: the skill does not choose it. If the session's model is the expert tier and nothing sits above it, "one tier above" means the same tier in a fresh context, one effort notch higher.

## The decision graph, per node

Answer six questions with yes or no. Write the answers down only when one is not obvious from the task's title.

| | Question |
|---|---|
| **C** | Is only the conclusion kept (the raw material would otherwise sit in an expensive context)? |
| **M** | Is it mechanical: no decision to make, and a check judges the whole result (a count, a diff, a gate, a URL that opens)? |
| **T** | Does a failure signal the producer did not write judge the whole deliverable (blind tests, differential harness, reference gate)? |
| **B** | Is the brief closed: deliverable, format and acceptance criteria written? |
| **E** | Would an undetected error cost a wrong decision, not just a rerun? |
| **L** | Will it run over 30 minutes or past one context? |

Take the first route that matches:

| Route | When | Model · effort | `check` |
|---|---|---|---|
| **R1** lookup | C | cheapest · low (medium past about five tool calls: at low, in a long agent prompt, this tier skips a search or stops early) | `spot` when exactness matters, else `none` |
| **R2** mechanical | M | generalist · medium | `mechanical` |
| **R3** judged by tests | T | expert · medium | `mechanical` |
| **R4** closed brief | B, no T | expert · medium | `user` if the user judges it by eye (a mock-up, a tone), else `peer`; `senior` if E |
| **R5** open judgement | neither T nor B | expert · medium | `senior` if E, else `peer` |
| **R6** reviewer | the node *is* a check on another node | `peer`: tier of the producer, fresh context · medium. `senior`: one tier above · medium, high when it is the last gate of the run (critic, retrospective judge) | the user, or none |

Effort modifiers on R3 to R5, one notch each, capped at xhigh: **+1 if E and the check is not mechanical; +1 if L.** `max` is never a default: it measures a ceiling.

A task that mixes routes is split: the expert agent keeps the judgement and delegates the lookup and the mechanical part.

## No node without a check

Quality is held by the check, not by the effort. Medium is safe only because something looks at the result.

| `check` | Who | Reads |
|---|---|---|
| `mechanical` | a script or gate, run by a generalist agent | the result |
| `peer` | an agent of the producer's tier that did not produce it | the deliverable and the brief, nothing else |
| `senior` | an agent one tier above | the deliverable and the brief, nothing else |
| `user` | the user, as a node with status `user` | the deliverable |
| `spot` | the parent, on the values whose exactness matters | the answer |

A production node (R3 to R5) for which none of these is possible starts at **high**, and its board note says so. A reviewer reads far less than the producer wrote and re-read, which is why raising the reviewer's tier is cheap and raising the producer's is not.

## When the result is not good enough

Sort the remarks before relaunching anything. Effort fixes execution, never a brief.

| What came back | Do | Trace |
|---|---|---|
| One or two pointed remarks | Fix in the same agent, same effort | `fixes=<n>` on the node |
| The brief lacked a fact, or the user changed their mind | Fix the brief, relaunch a fresh agent on the **same** model and effort | new node, `retry_of=<id> why=brief` |
| Three execution remarks or more, or one that undoes the structure, on something the brief did say | Relaunch a fresh agent, the brief plus the remarks, **effort +1** | new node, `retry_of=<id> why=execution` |
| Still failing at xhigh, with the context it needed | One tier above, at that tier's starting effort | new node, `retry_of=<id> why=execution` |

A relaunch is a new agent and a new node, never a change of effort inside a running agent: a top-level effort change rewrites the prompt cache. Three failed rounds on one check still go to the user (SKILL.md, Verification). An agent never escalates by itself: it reports back.

Medium first pays as long as few nodes are relaunched: with the costs below, medium-then-high is cheaper than high from the start while under 27 % (SWE-bench Pro) to 39 % (agentic coding) of the nodes need the second run. `references/calibration.md` sets the alarm at 25 %.

## Where the defaults come from

Anthropic's own measurements, API list prices, read on 2026-12-08 at https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence (through a page extraction: reopen the page before quoting a figure elsewhere). Cost is per attempt or per solved task.

| Config | Internal agentic coding | SWE-bench Pro subset | DeepResearch Bench II |
|---|---|---|---|
| Sonnet 5.5 medium | | 80.3 % · $0.07 | |
| Sonnet 5.5 high | | 87.6 % · $0.11 | 57.2 % · $1.11 |
| Opus 5.5 low | | 87.4 % · $0.12 | |
| Opus 5.5 medium | 86.6 % · $0.84 | 92.8 % · $0.22 | 59.6 % · $1.61 |
| Opus 5.5 high | 88.4 % · $1.38 | 95.3 % · $0.30 | |
| Opus 5.5 xhigh | | 96.7 % · $0.74 | |
| Fable 5.2 low | 88.9 % · $1.05 | 94.6 % · $0.39 | 54.5 % · $1.49 |
| Fable 5.2 medium | score not read · $1.34 | | 55.0 % · $2.16 |
| Fable 5.2 high | 93.5 % · $5.39 | 96.3 % · $1.39 | 57.7 % · $4.82 |

What the same page says, and the rule it gives here:

- Tune effort before changing model; if quality falls short, restore effort, then move up one tier at its default effort → the escalation table above.
- Move to the top tier only when the expert tier at xhigh or max still falls short (https://platform.claude.com/docs/en/about-claude/models/choosing-a-model, read 2026-12-08) → the top tier never produces first.
- Running low and replaying only the failures at high cost about 40 % less than all-high at the same pass rate, given a reliable failure signal → medium first, on nodes that have a check.
- An Opus 5.5 orchestrator with Sonnet 5.5 sub-agents matched Opus alone (F1 0.831 vs 0.827) for $139 vs $200 a run; a Fable 5.2 orchestrator with the same sub-agents cost $165 for F1 0.833 → delegation to the generalist pays; a top-tier orchestrator is a choice of the user, not a saving.
- An Opus 5.5 executor with a Fable 5.1 advisor gained 1.7 points, within noise, for 2.1 times the cost → no top-tier advisor on production nodes; the top tier reviews instead.
- xhigh is meant for agentic work over 30 minutes; on Fable 5.2 max costs more than xhigh for a small gain (https://platform.claude.com/docs/en/build-with-claude/effort, read 2026-12-08) → modifier L, and no max.

No design or front-end benchmark exists on these pages: R4 for a mock-up rests on the article https://claude.com/resources/articles/using-claude-opus-5-5-as-your-daily-driver-for-knowledge-work (read 2026-12-08), which puts interface prototypes and websites on Opus 5.5 starting at medium. These are coding and research benchmarks, not this skill's runs: the traces decide.

## Calibration log

One line per change of a default, newest first (`references/calibration.md` says when a change is allowed).

| Date | Route | Before → after | Evidence |
|---|---|---|---|
| 2026-12-08 | all | per-role table (researchers and code roles expert · high, top tier for personas and synthesis) → decision graph, expert · medium | Anthropic figures above; no trace yet |

## How the model is actually set (Claude Code mechanics)

- The model of a sub-agent is fixed at launch, in this order: the `model` parameter passed to the `Agent` call; otherwise the `model` in the agent type's frontmatter; otherwise it **inherits its parent's model**. An expert agent that forgets `model` launches another expert: that is the main cost leak. Always pass `model` explicitly.
- The effort is fixed at launch too: the `effort` parameter of the `Agent` call when the tool has one, otherwise the `effort` of the agent type's frontmatter, otherwise the session's level. Pass it explicitly, like `model`; when the harness offers no way to set it, write the level asked for in the node anyway and note `effort=inherited`.
- A `fork` always inherits the parent's model and ignores `model`: it is not a way to route to a cheaper tier.
- A sub-agent can only delegate if it has the `Agent` tool and its brief says so. Check both before relying on nested delegation; if sub-agents cannot delegate, the orchestrator launches the cheap steps itself.
- Keep the depth at three levels at most (orchestrator → agent → sub-agent): deeper chains lose the question on the way back up.

## When a sub-agent cannot launch an agent (measured 16/11/2026)

In cloud sessions a `general-purpose` sub-agent had no `Agent` tool: the pass-down line did nothing, and every run stayed at depth 1 (379 agents, none launched by another, no cheapest-tier call). Two ways round it, both tested on the same lookup (count the Swift files of two folders, right answer 69 and 39):

| Way | How | Measured |
|---|---|---|
| Direct call | The agent runs `claude -p "<question and answer format>" --model <cheaper model id> --tools Read,Glob,Grep --permission-mode default --output-format json < /dev/null` (prompt right after `-p`, stdin closed; `--tools` restricts the call to read-only tools, no shell; the JSON gives `result` and `total_cost_usd`). Wrapper: `scripts/ask.sh`. | One test, cloud session, 16/11/2026: right answer in 16 s for 0.013 $ on the cheapest tier, no turn of the parent. Each call loads its own fixed context (about 160 k tokens of system prompt, tools and skills): batch questions rather than firing hundreds. |
| Relay through the parent | The agent sends one line `ASK PARENT: <tier> · <precise question> · <answer format>` to its parent and hands back; the parent launches the cheaper agent and resumes the first one with the answer | One test, same day: works. The agent cannot wait for the reply: one round trip of about a minute and one full re-read of the agent's context (60 k tokens in the test) per ask. The parent handles an ask as soon as it arrives. |

Prefer the direct call; keep the relay for agents without a shell. Run a 30-second dry run of whichever you rely on before the first wave.

**Threshold.** One turn of an expert agent costs the re-read of its whole context (about 0.06 $ at 150 k tokens of context on a 4 $/MTok input tier with cache reads at a tenth; twice that on the top tier). One complete call on the cheapest tier costs about a cent. The agent spends one turn to launch the call either way, so: a single command, it runs itself; a lookup whose conclusion is all it keeps, or a mechanical check, that would take it two turns or more, it delegates, and the material read stays out of its context. Exactness is never delegated without a check afterwards (table below).

## The recursion rule

- An agent may launch agents of **its own tier or cheaper**, never a more expensive one. If it needs more judgement than it has, it reports back to its parent with the question instead of escalating by itself.
- Every brief ends with the **pass-down line**: "You may launch sub-agents. Choose their tier and effort with `references/model-routing.md` (path: `<absolute path of this file>`): lookup whose conclusion is all you keep → cheapest (`Explore`), low; mechanical with a check → generalist, medium; judgement → your tier at most, medium. Never a tier above yours and never a higher effort because a result disappointed you: report back instead. Put this same line in every brief you write."
- The orchestrator records, per node, the route, the model and effort planned, the check, and what happened (`fixes`, `retry_of`, `why`); tokens per model come from the transcripts, cache reads included. `scripts/trace.py` turns that into the traces that calibrate this file.

## When delegating a lookup wins, and when it loses

| Situation | Delegate to the cheapest tier? | Why |
|---|---|---|
| Wide search where only the conclusion is kept | Yes | Done by the agent, everything read stays in its window and is re-sent on each of its 50 to 100 later turns (500 M of the 566 M tokens of the Guild run were cache reads). |
| Content the agent needs in full (a module to port line by line, a spec to make pass) | No | It will read it again anyway: double cost. |
| A small lookup (one `grep`, one `ls`) | No | A sub-agent costs a few thousand tokens and 30 s to 2 min, more than the lookup. |
| Anything that needs exactness (signatures, formats, numbers) | No, or verify afterwards | A sub-agent's summary can be wrong. |

On the Guild run the routing paid off on mechanics (19 Sonnet tasks, 1 redone on Opus; merges and gates at ~1 % of tokens) but not on the bill: 80 % of tokens were Opus contexts re-read; the cost lever is context length, not model tier.

## Examples

- A mock-up of a site on a given art direction, three named themes: B yes (deliverable and themes written), no T, judged by eye → R4, expert · medium, `check: user`. Two remarks on spacing: fixed in the same agent. "The second theme ignores the palette of the brief": relaunch at high, `why=execution`. "I wanted a dark theme too": brief fixed, relaunch at medium, `why=brief`.
- A migration: the session's model orchestrates; blind testers are R4 with E (a wrong assertion locks a wrong behaviour in: expert · high, `check: senior`); implementers are R3 (the blind tests judge them → expert · medium, failures relaunched at high); each implementer sends "where is this type used" to R1; merges and gate reruns are R2.
- A report over 40 pages of docs: the writer is R4 (expert · medium, `check: peer`), one R1 lookup per page to extract a fact, the URL check is R2.
- A generalist validating 300 URLs (R2) may launch cheapest sub-agents to open batches and return status lines, never an expert.
