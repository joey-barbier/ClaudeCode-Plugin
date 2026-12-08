#!/usr/bin/env python3
"""Routing traces of the runs: what was planned for each task, and how it held.

  python3 -I trace.py append <board-dir> <traces.jsonl> [--session <main transcript .jsonl>]
      One line per task of <board-dir>/graph.json is written to <traces.jsonl> (the lines of the same run are replaced,
      so it can be run again at the end of the run). Tokens per task are read from the transcripts when they are there.
  python3 -I trace.py report <traces.jsonl> [more.jsonl ...] [--weeks N] [--min N]
      Several files are read as one (a run present in two files counts once). Per route (R1..R6 of references/model-routing.md): tasks, first-pass rate, relaunches by cause, tokens per accepted
      task, and one flag. --weeks keeps the runs of the last N weeks (default: all); --min is the number of tasks under
      which a route gets no flag (default 8).

The traces hold task ids, titles, roles, models and counts. No content of the run, no secret.
"""
import collections
import datetime
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TIERS = ('haiku', 'sonnet', 'opus', 'fable')
EFFORTS = ('low', 'medium', 'high', 'xhigh', 'max')
EXEC_ALARM, BRIEF_ALARM, QUIET_FIXES, QUIET_RUNS = 0.25, 0.25, 0.10, 3


def rank(value, scale):
    v = (value or '').lower()
    return next((i for i, k in enumerate(scale) if k in v), -1)


def append(board, out, session):
    sys.path.insert(0, os.path.join(HERE, 'board'))
    import build  # usage(), allin(): the same token reading as the board

    G = json.load(open(os.path.join(board, 'graph.json'), encoding='utf-8'))
    run = G['start']
    session = session or G.get('session')
    if not session:
        t0 = build.ts(run).timestamp()
        cands = [p for p in glob.glob(os.path.expanduser('~/.claude/projects/*/*.jsonl')) if os.path.getmtime(p) >= t0]
        session = max(cands, key=os.path.getmtime) if cands else None
    agents = {}
    if session and os.path.exists(session):
        for p in glob.glob(session[:-6] + '/subagents/**/agent-*.jsonl', recursive=True):
            by, _, _ = build.usage(p)
            tot = collections.Counter()
            for c in by.values():
                tot.update(c)
            agents[os.path.basename(p)[6:-6]] = tot
    lines = []
    for n in G['nodes']:
        tot = collections.Counter()
        for aid in n.get('agents', []):
            tot.update(agents.get(aid, {}))
        try:
            fixes = int(n.get('fixes') or 0)
        except ValueError:
            fixes = 0
        lines.append(dict(run=run, run_title=G.get('title', ''), id=n['id'], title=n.get('title', '')[:80],
                          role=n.get('role', ''), route=n.get('route', ''), check=n.get('check', ''),
                          model=n.get('model', ''), effort=n.get('effort', ''), status=n.get('status', ''),
                          fixes=fixes, retry_of=n.get('retry_of', ''), why=n.get('why', ''),
                          tokens=build.allin(tot) if tot else None, output=tot['output_tokens'] if tot else None,
                          turns=tot['turns'] if tot else None))
    kept = []
    if os.path.exists(out):
        for line in open(out, encoding='utf-8'):
            try:
                if json.loads(line).get('run') != run:
                    kept.append(line.rstrip('\n'))
            except ValueError:
                continue
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tmp = out + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        for line in kept:
            f.write(line + '\n')
        for d in lines:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    os.replace(tmp, out)
    routed = sum(1 for d in lines if d['route'])
    print('trace: %d tasks of run %s written to %s · %d with a route · tokens %s' % (
        len(lines), run, out, routed, 'read' if agents else 'not found (no transcript)'))


def report(paths, weeks, minimum):
    rows, got = [], set()
    for path in paths:
        for line in open(path, encoding='utf-8'):
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if (d.get('run'), d.get('id')) not in got:
                got.add((d.get('run'), d.get('id')))
                rows.append(d)
    if weeks:
        limit = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(weeks=weeks)
        rows = [d for d in rows if datetime.datetime.fromisoformat(d['run'].replace('Z', '+00:00')) >= limit]
    runs = sorted({d['run'] for d in rows})
    by_run = collections.defaultdict(dict)
    for d in rows:
        by_run[d['run']][d['id']] = d
    retries = collections.defaultdict(list)          # (run, root id) -> its relaunches, in file order
    for d in rows:
        if d.get('retry_of'):
            root, seen = d, set()
            while root.get('retry_of') and root['retry_of'] in by_run[d['run']] and root['id'] not in seen:
                seen.add(root['id'])
                root = by_run[d['run']][root['retry_of']]
            retries[(d['run'], root['id'])].append(d)

    stats = collections.defaultdict(lambda: collections.Counter())
    plans = collections.defaultdict(collections.Counter)
    seen_runs = collections.defaultdict(set)
    unrouted = 0
    for d in rows:
        if d.get('retry_of') or not d.get('model') or d.get('status') == 'user' or d.get('role') in ('orchestrator', 'user'):
            continue
        if not d.get('route'):
            unrouted += 1
            continue
        chain = [d] + retries.get((d['run'], d['id']), [])
        s = stats[d['route']]
        if chain[-1].get('status') != 'done':
            s['open'] += 1
            continue
        s['n'] += 1
        seen_runs[d['route']].add(d['run'])
        plans[d['route']]['%s · %s' % (d['model'], d['effort'])] += 1
        causes = set()
        for prev, nxt in zip(chain, chain[1:]):
            if nxt.get('why') == 'brief':
                causes.add('brief')
            elif rank(nxt.get('model'), TIERS) > rank(prev.get('model'), TIERS):
                causes.add('tier')
            else:
                causes.add('effort')
        if 'tier' in causes:
            s['tier'] += 1
        elif 'effort' in causes:
            s['effort'] += 1
        elif 'brief' in causes:
            s['brief'] += 1
        elif d.get('fixes'):
            s['fixed'] += 1
        else:
            s['first'] += 1
        tok = [c.get('tokens') for c in chain]
        if all(t is not None for t in tok):
            s['tokens'] += sum(tok)
            s['tokens_n'] += 1

    def pct(a, b):
        return '%d %%' % round(100 * a / b) if b else '—'

    print('# Routing traces · %d run(s)%s · %s' % (len(runs), ' of the last %d weeks' % weeks if weeks else '',
                                                   ('%s → %s' % (runs[0][:10], runs[-1][:10])) if runs else 'no run'))
    print()
    print('| Route | Tasks | Runs | Usual plan | First pass | Fixed in place | Relaunched: brief | Relaunched: effort | Relaunched: tier | Tokens per accepted task | Flag |')
    print('|---|---|---|---|---|---|---|---|---|---|---|')
    for route in sorted(stats):
        s, n = stats[route], stats[route]['n']
        execs = s['effort'] + s['tier']
        if n < minimum:
            flag = 'not enough tasks (%d < %d)' % (n, minimum)
        elif execs / n >= EXEC_ALARM:
            flag = 'UNDER-CALIBRATED: raise this route one effort notch (one tier if it is already at xhigh)'
        elif s['brief'] / n >= BRIEF_ALARM:
            flag = 'BRIEF: fix the brief template of this route; routing stays'
        elif execs == 0 and s['fixed'] / n <= QUIET_FIXES and len(seen_runs[route]) >= QUIET_RUNS:
            flag = 'DOWN-SWEEP: replay one or two tasks one notch lower with the same check'
        else:
            flag = 'ok'
        plan = plans[route].most_common(1)[0][0] if plans[route] else '—'
        tok = '%d k' % round(s['tokens'] / s['tokens_n'] / 1000) if s['tokens_n'] else '—'
        print('| %s | %d%s | %d | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            route, n, ' (+%d open)' % s['open'] if s['open'] else '', len(seen_runs[route]), plan, pct(s['first'], n),
            pct(s['fixed'], n), pct(s['brief'], n), pct(s['effort'], n), pct(s['tier'], n), tok, flag))
    print()
    if unrouted:
        print('%d task(s) with a model but no route: they are not counted. Give every node a route.' % unrouted)
    print('Alarms: relaunched for execution (effort + tier) at %d %% or more → under-calibrated; relaunched for the brief at %d %% '
          'or more → brief template; no execution relaunch, %d %% fixed in place at most, over %d runs or more → down-sweep.'
          % (EXEC_ALARM * 100, BRIEF_ALARM * 100, QUIET_FIXES * 100, QUIET_RUNS))


def main():
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == 'append':
        append(a[1], a[2], a[a.index('--session') + 1] if '--session' in a else None)
    elif len(a) >= 2 and a[0] == 'report':
        files = []
        for x in a[1:]:
            if x.startswith('--'):
                break
            files.append(x)
        report(files, int(a[a.index('--weeks') + 1]) if '--weeks' in a else 0, int(a[a.index('--min') + 1]) if '--min' in a else 8)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
