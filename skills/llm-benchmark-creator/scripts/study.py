#!/usr/bin/env python3
"""Plan an offline study and analyze graded submissions. This tool never runs agents or grades work."""
import argparse
import hashlib
import json
import os
import random
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path


def check(condition, error):
    if not condition:
        raise ValueError(error)


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), 'Duplicate JSON key')
    return obj


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    raw = path.read_bytes()
    value = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    encode(value)
    return value, digest(raw)


def positive(n):
    return type(n) is int and n > 0


def text(value):
    return type(value) is str and value.strip() == value and bool(value)


def fingerprint(value):
    return text(value) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


def fields(obj, required, optional=''):
    keys = set(required.split())
    check(type(obj) is dict and keys <= set(obj) <= keys | set(optional.split()),
          'Check the object fields. Required fields include ' + required)


def validate(index, config):
    fields(index, 'suite_sha256 tasks')
    check(fingerprint(index['suite_sha256']) and type(index['tasks']) is list and index['tasks'],
          'Provide the suite digest and task list')
    tasks = {}
    for row in index['tasks']:
        fields(row, 'id source level public_sha256', 'area')
        key = row['id']
        check(text(key) and key not in tasks and text(row['source']) and positive(row['level'])
              and fingerprint(row['public_sha256']) and ('area' not in row or text(row['area'])),
              'Invalid task ID, source, level, area or handout digest')
        tasks[key] = row
    levels = sorted({t['level'] for t in tasks.values()})
    check(levels == list(range(1, len(levels) + 1)), 'Number levels consecutively starting at one')
    fields(config, 'purpose protocol seed marks systems', 'only resamples')
    check(config['purpose'] in ('demo', 'pilot', 'confirm') and text(config['protocol'])
          and text(config['seed']), 'Check the study purpose, protocol and shuffle seed')
    marks = config['marks']
    check(type(marks) is list and marks and all(map(positive, marks)) and sorted(set(marks)) == marks,
          'Checkpoint times in seconds must increase strictly')
    check(type(config['systems']) is list and config['systems'], 'Specify at least one participant')
    ids = set()
    for system in config['systems']:
        fields(system, 'id profile repeats')
        check(text(system['id']) and system['id'] not in ids and text(system['profile'])
              and positive(system['repeats']), 'Provide unique system IDs, profiles and positive repeat counts')
        ids.add(system['id'])
    only = config.get('only', list(tasks))
    check(type(only) is list and only and all(text(k) and k in tasks for k in only)
          and len(set(only)) == len(only), 'Check the selected tasks')
    draws = config.get('resamples', 0)
    check(type(draws) is int and (draws == 0 or draws >= 40 * max(1, len(levels) - 1)),
          'Use zero resamples or at least 40 per boundary')
    return tasks, set(only)


def schedule(index, config, previous=None):
    """Choose the supplement from the previous plan without reading outcomes."""
    tasks, chosen = validate(index, config)
    excluded = None
    if previous is not None:
        first, pin = previous
        verify_plan(first)
        check(first['index'] == index and first['config'] == config and first['excluded'] is None,
              'A supplement requires the original plan with the same index and configuration')
        excluded = pin
        chosen = set(tasks) - chosen
        check(chosen, 'All tasks have already been assigned')
    assignments = []
    for system in config['systems']:
        for repeat in range(1, 1 + system['repeats']):
            def key(task):
                return digest(encode([config['seed'], system['id'], repeat, task]))
            ordered = sorted(chosen, key=key)
            for name in ordered:
                assignments.append(dict(system=system['id'], repeat=repeat, task=name))
    return dict(schema=1, index=index, config=config, excluded=excluded, assignments=assignments)


def verify_plan(plan):
    fields(plan, 'schema index config excluded assignments')
    check(type(plan['schema']) is int and plan['schema'] == 1, 'Unknown plan version')
    config = plan['config']
    previous = None
    if plan['excluded'] is not None:
        check(fingerprint(plan['excluded']), 'Expected a digest of the first plan')
        original = schedule(plan['index'], config)
        previous = (original, digest(encode(original)))
    expect = schedule(plan['index'], config, previous)
    check(encode(expect) == encode(plan), 'Cannot reproduce this plan from its configuration')


def template(plan, pin):
    rows = [dict(a, end='pending', receipt_sha256=None, public_sha256=None,
                 submission_sha256=None, points=[], reason='') for a in plan['assignments']]
    return dict(plan_sha256=pin, status='open', rows=rows)


def identity(row):
    return row['system'], row['repeat'], row['task']


def observations(plan, pin, results):
    fields(results, 'plan_sha256 status rows')
    check(results['plan_sha256'] == pin, 'Plan digest mismatch')
    check(results['status'] in ('open', 'closed', 'stopped') and type(results['rows']) is list,
          'Check the journal status and rows')
    tasks = {row['id']: row for row in plan['index']['tasks']}
    expected = {identity(row) for row in plan['assignments']}
    seen = set()
    rows = {}
    for row in results['rows']:
        fields(row, 'system repeat task end receipt_sha256 public_sha256 submission_sha256 points reason')
        k = identity(row)
        check(positive(row['repeat']) and k in expected and k not in rows, 'Unknown or duplicate assignment')
        end, receipt, points = row['end'], row['receipt_sha256'], row['points']
        check(type(row['reason']) is str and type(points) is list, 'Check the reason and checkpoint results')
        check(end in ('done', 'timeout', 'technical', 'cancelled', 'pending'), 'Unknown run outcome')
        if end != 'pending':
            check(fingerprint(receipt) and receipt not in seen, 'Each attempt needs a unique receipt')
            seen.add(receipt)
        else:
            check(results['status'] != 'closed' and receipt is None, 'Unfinished assignment')
        if row['public_sha256'] is not None or points:
            check(row['public_sha256'] == tasks[row['task']]['public_sha256'], 'Handout version mismatch')
        if points:
            check(end in ('done', 'timeout') and fingerprint(row['submission_sha256'])
                  and len(points) == len(plan['config']['marks']) and points[-1] != 'unknown'
                  and set(points) <= {'pass', 'fail', 'unknown', 'limit'},
                  'Unverified submission, invalid checkpoints or missing final grade')
        else:
            check(end != 'done' and (end == 'pending' or row['reason'].strip())
                  and (row['submission_sha256'] is None or fingerprint(row['submission_sha256'])),
                  'Explain the missing result. Keep ungraded snapshots separately')
            if row['submission_sha256'] is not None:
                check(end != 'pending' and row['public_sha256'] is not None,
                      'Link the saved submission to its handout')
        rows[k] = row
    check(set(rows) == expected, 'Keep all assignments, including missing observations')
    return rows


def percent(x):
    return round(100 * x, 6)


def streak(seq, optimistic, allow_limit):
    """Length of the final run of passes. Uncertainty affects the upper bound only."""
    n = 0
    for state in reversed(seq):
        if state == 'pass' or (optimistic and (state == 'unknown' or (allow_limit and state == 'limit'))):
            n += 1
        else:
            break
    return n


def superiority(left, right):
    ordered = sorted(right)
    total = sum(bisect_left(ordered, x) + bisect_right(ordered, x) for x in left)
    return total / (2 * len(left) * len(right))


def per_pass(points, left, right, allow_limit=False):
    """Return win rates with half credit for ties and pass-rate gaps under both extreme interpretations."""
    limits = []
    for optimistic in (False, True):
        a = [streak(points[t], optimistic, allow_limit) for t in left]
        b = [streak(points[t], not optimistic, allow_limit) for t in right]
        gap = sum(x > 0 for x in a) / len(a) - sum(x > 0 for x in b) / len(b)
        limits.append((superiority(a, b), gap))
    return limits[0] + limits[1]


def average(items):
    return tuple(sum(values) / len(values) for values in zip(*items))


def compare(table, left, right, allow_limit=False):
    if not left or not right:
        return None
    return average([average([per_pass(p, left, right, allow_limit) for p in passes.values()])
                    for passes in table.values()])


def group_stats(rows, marks):
    observed = [r['points'] for r in rows if r['points']]
    n = len(rows)
    m = len(observed)
    passed = sum(seq[-1] == 'pass' for seq in observed)
    counts = [[sum(streak(seq, opt, False) >= len(marks) - i for seq in observed)
               for opt in (False, True)] for i in range(len(marks))]
    half = [next((t for t, bounds in zip(marks, counts) if m and 2 * bounds[k] >= m), None)
            for k in (1, 0)]
    return dict(assigned=n, graded=m, passed=passed, missing=n-m,
                limited=sum(seq[-1] == 'limit' for seq in observed),
                timed_and_graded=sum(bool(r['points']) and r['end'] == 'timeout' for r in rows),
                ungraded_by_end=dict(Counter(r['end'] for r in rows if not r['points'])),
                success_pct=percent(passed/m) if m else None,
                possible_pct=[percent(passed/n), percent((passed+n-m)/n)] if n else None,
                stable_counts=counts, half_seconds=half if len(marks) > 1 else None)


def bootstrap(table, left, right, source, count, seed, tests):
    """Use a paired cluster bootstrap with one source draw shared across the entire panel."""
    blocks = defaultdict(lambda: ([], []))
    for side, group in enumerate((left, right)):
        for key in group:
            blocks[source[key]][side].append(key)
    if not count or any(len({source[k] for k in group}) < 2 for group in (left, right)):
        return None
    rng = random.Random(seed)
    samples = []
    clusters = [blocks[key] for key in sorted(blocks)]
    empty = 0
    for _ in range(count):
        sample = rng.choices(clusters, k=len(clusters))
        a, b = ([t for pair in sample for t in pair[side]] for side in (0, 1))
        bounds = compare(table, a, b)
        if bounds is None:
            empty += 1
        else:
            samples.append(bounds)
    # Empty groups yield no estimate. Keep those draws in the accounting.
    result = dict(requested=count, empty=empty, sources=len(blocks), simultaneous_metrics=2*tests)
    if len(samples) < 40 * tests:
        result['lower'] = None
    else:
        rank = int((len(samples) - 1) * 0.05 / (2 * tests))
        result['lower'] = dict(earlier_pct=percent(sorted(v[0] for v in samples)[rank]),
                               gap_pp=percent(sorted(v[1] for v in samples)[rank]))
    return result


def edge(table, left, right, tasks, config, level, boundaries):
    timed = len(config['marks']) > 1

    def metrics(values):
        if values is None:
            return None
        lo, low_gap, hi, high_gap = map(percent, values)
        return dict(earlier_pct=[lo, hi] if timed else None, gap_pp=[low_gap, high_gap])

    info = dict(left=level, right=level+1, common=[len(left), len(right)])
    if not left or not right:
        return dict(info, estimate=None, reason='No common sample spanning both levels')
    src = {t: tasks[t]['source'] for t in left + right}
    info['sources'] = [len({src[t] for t in side}) for side in (left, right)]
    info['estimate'] = metrics(compare(table, left, right))
    info['limits_uncertain'] = metrics(compare(table, left, right, True))
    info['by_system'] = {name: metrics(compare({name: passes}, left, right))
                         for name, passes in table.items()}
    info['by_pass'] = {name: {k: metrics(per_pass(p, left, right)) for k, p in passes.items()}
                       for name, passes in table.items()}

    def omit(label, field):
        a, b = ([t for t in side if tasks[t][field] != label] for side in (left, right))
        return metrics(compare(table, a, b))

    info['without_source'] = {s: omit(s, 'source') for s in sorted(set(src.values()))}
    info['without_system'] = {}
    info['without_pass'] = []
    if len(table) > 1:
        for name in table:
            remaining = {other: v for other, v in table.items() if other != name}
            info['without_system'][name] = metrics(compare(remaining, left, right))
    for name, passes in table.items():
        if len(passes) < 2:
            continue
        for repeat in passes:
            reduced = dict(table)
            reduced[name] = {k: p for k, p in passes.items() if k != repeat}
            info['without_pass'].append(dict(system=name, repeat=repeat,
                                             estimate=metrics(compare(reduced, left, right))))
    if all('area' in tasks[t] for t in left + right):
        info['areas'] = {}
        within = []
        for area in sorted({tasks[t]['area'] for t in left + right}):
            a, b = ([t for t in side if tasks[t]['area'] == area] for side in (left, right))
            own = compare(table, a, b)
            within.append(own)
            info['areas'][area] = dict(common=[len(a), len(b)], inside=metrics(own),
                                       without=omit(area, 'area'))
        info['area_balanced'] = metrics(average(within)) if all(within) else None
    info['resampling'] = bootstrap(table, left, right, src, config.get('resamples', 0),
                                   config['seed'] + '/' + str(level), boundaries)
    if not timed and info['resampling'] and info['resampling']['lower']:
        info['resampling']['lower']['earlier_pct'] = None
    return info


def report(plan, pin, results):
    rows = observations(plan, pin, results)
    cfg = plan['config']
    tasks, _ = validate(plan['index'], cfg)
    levels = sorted({t['level'] for t in tasks.values()})
    names = [s['id'] for s in cfg['systems']]
    table = {s['id']: {i: {} for i in range(1, s['repeats']+1)} for s in cfg['systems']}
    grouped = defaultdict(list)
    for (name, repeat, key), row in rows.items():
        grouped[name, tasks[key]['level']].append(row)
        if row['points']:
            table[name][repeat][key] = row['points']
    common = set.intersection(*(set(p) for passes in table.values() for p in passes.values()))
    matched = {level: sorted(t for t in common if tasks[t]['level'] == level) for level in levels}
    systems = {}
    for name in names:
        changes = []
        for t in common:
            if len({p[t][-1] == 'pass' for p in table[name].values()}) > 1:
                changes.append(t)
        systems[name] = dict(
            groups={level: group_stats(grouped[name, level], cfg['marks']) for level in levels},
            total=group_stats([r for level in levels for r in grouped[name, level]], cfg['marks']),
            common_groups={level: group_stats([r for r in grouped[name, level] if r['task'] in common],
                                             cfg['marks']) for level in levels},
            common_total=group_stats([r for level in levels for r in grouped[name, level]
                                      if r['task'] in common], cfg['marks']),
            changed_on_common=sorted(changes))
    edges = [edge(table, matched[i], matched[i+1], tasks, cfg, i, len(levels)-1) for i in levels[:-1]]
    missing = sum(not r['points'] for r in rows.values())
    chosen = {r['task'] for r in rows.values()}
    complete = results['status'] == 'closed' and not missing
    return dict(plan_sha256=pin, suite_sha256=plan['index']['suite_sha256'], purpose=cfg['purpose'],
                status=results['status'], complete=complete, marks=cfg['marks'],
                all_tasks_covered=complete and common == set(tasks),
                descriptive_only=not complete or cfg['purpose'] != 'confirm',
                assigned=len(rows), graded=len(rows)-missing, common=matched,
                unassigned=sorted(set(tasks) - chosen), outside_common=sorted(chosen - common),
                systems=systems, edges=edges,
                note='These estimates describe the supplied observations. Check original receipts, '
                     'prespecified criteria, completeness and source independence separately.')


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    verbs = cli.add_subparsers(dest='action', required=True)
    for action, help_text in [('plan', 'Assign tasks in a reproducible order'),
                              ('template', 'Create a blank journal from a plan'),
                              ('report', 'Compare recorded grades')]:
        p = verbs.add_parser(action, help=help_text, allow_abbrev=False)
        if action == 'plan':
            p.add_argument('index', type=Path)
            p.add_argument('config', type=Path)
            p.add_argument('--exclude', type=Path, help='Original plan for a supplementary study')
        else:
            p.add_argument('plan', type=Path)
            if action == 'report':
                p.add_argument('journal', type=Path)
        p.add_argument('--out', type=Path, help='Write to a new file instead of standard output')
    args = cli.parse_args()
    os.umask(0o077)
    if args.action == 'plan':
        config, _ = read(args.config)
        index, _ = read(args.index)
        result = schedule(index, config, read(args.exclude) if args.exclude else None)
        verify_plan(result)
    else:
        plan, pin = read(args.plan)
        verify_plan(plan)
        if args.action == 'template':
            result = template(plan, pin)
        else:
            journal, track = read(args.journal)
            result = report(plan, pin, journal)
            result['journal_sha256'] = track
    data = encode(result)
    if args.out:
        with args.out.open('xb') as output:
            output.write(data)
        print('SHA-256', digest(data))
    else:
        sys.stdout.buffer.write(data)


if __name__ == '__main__':
    try:
        main()
    except (KeyError, OSError, TypeError, ValueError, RecursionError, OverflowError) as exc:
        sys.exit('Analysis stopped — ' + str(exc))
