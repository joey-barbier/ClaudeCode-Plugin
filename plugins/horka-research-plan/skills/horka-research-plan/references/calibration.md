# Calibration — traces of every run, a review every few weeks

The routing graph of `references/model-routing.md` starts from Anthropic's benchmarks, which are not this skill's runs. Each run therefore leaves a trace of what it planned for every task and how that held; every few weeks the user reads the report and changes at most one default. The skill does not rewrite itself: it produces the evidence, the user decides.

## What a node records

Four fields are set when the node is written, three while the run moves (all through `scripts/board/set.py <board> <id> <status> key=value`):

| Field | Set when | Value |
|---|---|---|
| `route` | the node is written | `R1` to `R6`, from the decision graph |
| `model`, `effort` | the node is written | what the graph gave, modifiers applied. Never edited afterwards: a change is a new node |
| `check` | the node is written | `mechanical`, `peer`, `senior`, `user`, `spot` or `none` |
| `fixes` | a remark is fixed in the same agent | the count so far |
| `retry_of` | a relaunch node is added | the id of the node it replaces (the replaced node is set to `failed`) |
| `why` | same | `brief` (a fact was missing, or the user changed their mind) or `execution` (the brief said it, the result missed it) |

`why` is the field that keeps the numbers honest. A relaunch for the brief says nothing about the model; only `execution` relaunches count against a route.

## Where the traces live

One file for all projects, since a route is calibrated on every run, not on one repository: `~/.claude/research-plan-traces.jsonl` on the user's machine. In a session whose home folder does not outlive it (a cloud session), write `research-plan-traces.jsonl` next to the lessons file (`references/retrospective.md` lists the places) and say so in the delivery summary; the report reads several files as one.

At the end of every run, in Phase 5, after the board's last rebuild:

```bash
python3 -I <skill>/scripts/trace.py append <board folder> ~/.claude/research-plan-traces.jsonl
```

One line per task: run, id, title (80 characters), role, route, check, model, effort, status, fixes, retry_of, why, tokens (all-in, cache reads included), output tokens, turns. No content of the run. Running it twice replaces the run's lines.

## The review (every 4 weeks, or when the user asks "calibre le routage", "où en est le routage")

```bash
python3 -I <skill>/scripts/trace.py report ~/.claude/research-plan-traces.jsonl [other files] --weeks 4
```

Per route it gives the tasks, the usual plan, the share accepted on the first pass, fixed in place, relaunched for the brief, relaunched at a higher effort, relaunched on a higher tier, the tokens per accepted task (relaunches included) and one flag:

| Flag | Rule | What the user may change |
|---|---|---|
| not enough tasks | under 8 accepted tasks on the route | nothing; widen `--weeks` |
| UNDER-CALIBRATED | 25 % or more relaunched for execution | the route's starting effort, one notch up; one tier up if it already starts at xhigh |
| BRIEF | 25 % or more relaunched for the brief | the brief template of that role in `references/briefs.md`; the route stays |
| DOWN-SWEEP | no execution relaunch, 10 % fixed in place at most, over 3 runs or more | nothing yet: the next run replays one or two tasks of the route one notch lower, with the same check, as its one experiment |
| ok | anything else | nothing |

Why 25 %: starting at medium and relaunching at high is cheaper than starting at high while fewer than 27 % to 39 % of the tasks are relaunched (figures in `references/model-routing.md`). Above that, the cheap default is the expensive one. A route that never relaunches is not proof either: a task that passes at high does not say medium would have failed, which is what the down-sweep tests.

Rules of the review:

1. **One change per review**, the same reason as one experiment per run: two changes cannot be told apart in the next report.
2. **Judge on tokens per accepted task**, relaunches included, never on the first attempt: a failed attempt is paid too.
3. **A down-sweep is confirmed before it becomes a default**: the lower notch must pass the same check on the replayed tasks in two runs.
4. **Every change is one line in the calibration log** of `references/model-routing.md` (date, route, before → after, tasks and rate that justify it), made in the plugin's source repository. The installed copy of the skill is a cache: editing it changes nothing.
5. A check that let something through (found later by the user, in prod, by another pass) is not a routing problem: it becomes a rule in the lessons file (`references/retrospective.md`, reviewer misses), and the node's `check` goes up one kind (`peer` → `senior`) for that role.

Present the review to the user as the report table, the one change proposed, and the diff of `references/model-routing.md` it means. Change nothing without their go.
