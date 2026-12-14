"""Exercise protocol invariants and verify the arithmetic using independent small examples."""
from copy import deepcopy
import hashlib
import importlib.util
import itertools
from pathlib import Path
import unittest

FILE = Path(__file__).resolve().parents[1] / 'skills/llm-benchmark-creator/scripts/study.py'
SPEC = importlib.util.spec_from_file_location('study', FILE)
study = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(study)


def fingerprint(s):
    return hashlib.sha256(s.encode()).hexdigest()


def fixture():
    # Deliberately use variable group sizes, nonnumeric IDs and an overlapping source.
    tasks = [dict(id=key, level=level, source=source, area=area, public_sha256=fingerprint(key))
             for key, level, source, area in [
                 ('first', 1, 'a', 'east'), ('second', 1, 'b', 'west'),
                 ('third', 2, 'c', 'west'), ('fourth', 2, 'a', 'east'), ('fifth', 2, 'd', 'east'),
                 ('sixth', 3, 'e', 'west'), ('seventh', 3, 'f', 'east')]]
    index = dict(suite_sha256=fingerprint('revision'), tasks=tasks)
    config = dict(purpose='pilot', protocol='Fictional tasks, fixed conditions', seed='fixed',
                  marks=[5, 9, 27], systems=[dict(id='one', profile='x', repeats=1),
                                            dict(id='two', profile='y', repeats=2)])
    return index, config


def make(index, config):
    plan = study.schedule(index, config)
    study.verify_plan(plan)
    pin = study.digest(study.encode(plan))
    entries = {t['id']: t for t in index['tasks']}
    book = study.template(plan, pin)
    book['status'] = 'closed'
    for n, row in enumerate(book['rows']):
        t = entries[row['task']]
        seq = ['pass' if i >= t['level']-1 else 'fail' for i in range(len(config['marks']))]
        row.update(end='done', receipt_sha256=fingerprint('event'+str(n)),
                   submission_sha256=fingerprint('work'+str(n)),
                   public_sha256=t['public_sha256'], points=seq)
    return plan, pin, book


class Protocol(unittest.TestCase):
    def setUp(self):
        self.index, self.cfg = fixture()
        self.plan, self.pin, self.book = make(self.index, self.cfg)

    def report(self):
        return study.report(self.plan, self.pin, self.book)

    def test_custom_ids_levels_and_repeats(self):
        summary = self.report()
        self.assertEqual(summary['assigned'], 21)
        self.assertEqual(len(summary['edges']), 2)
        self.assertEqual(summary['edges'][0]['common'], [2, 3])
        self.assertEqual(summary['edges'][1]['common'], [3, 2])
        self.assertEqual(summary['systems']['two']['groups'][2]['half_seconds'], [9, 9])
        for edge in summary['edges']:
            self.assertEqual(edge['estimate']['gap_pp'], [0, 0])
            self.assertEqual(edge['estimate']['earlier_pct'], [100, 100])
            self.assertEqual(edge['area_balanced'], edge['estimate'])
            self.assertEqual(len(edge['without_pass']), 2)
            self.assertEqual(len(edge['without_system']), 2)

    def test_no_level_comparisons_for_one_group(self):
        for item in self.index['tasks']:
            item['level'] = 1
        result = study.report(*make(self.index, self.cfg))
        self.assertFalse(result['edges'])
        self.assertTrue(result['all_tasks_covered'])

    def test_final_only(self):
        self.cfg['marks'] = [15]
        self.cfg['resamples'] = 150
        result = study.report(*make(self.index, self.cfg))
        edge = result['edges'][0]
        self.assertIsNone(edge['estimate']['earlier_pct'])
        self.assertEqual(edge['estimate']['gap_pp'], [100, 100])
        self.assertIsNone(edge['resampling']['lower']['earlier_pct'])

    def test_no_source_or_system_left(self):
        self.cfg['systems'] = self.cfg['systems'][:1]
        for item in self.index['tasks']:
            item['source'] = 'same'
        result = study.report(*make(self.index, self.cfg))
        for edge in result['edges']:
            self.assertIsNone(edge['without_source']['same'])
            self.assertFalse(edge['without_system'])

    def test_extra_plan_is_exact_complement(self):
        self.cfg['only'] = ['first', 'fourth', 'fifth']
        first = study.schedule(self.index, self.cfg)
        pin = study.digest(study.encode(first))
        more = study.schedule(self.index, self.cfg, (first, pin))
        study.verify_plan(more)
        a, b = [set(map(study.identity, plan['assignments'])) for plan in (first, more)]
        self.assertFalse(a & b)
        self.assertEqual(a | b, set(map(study.identity, self.plan['assignments'])))
        self.assertEqual(more, study.schedule(self.index, self.cfg, (first, pin)))
        altered = deepcopy(self.cfg)
        altered['seed'] = 'different'
        with self.assertRaises(ValueError):
            study.schedule(self.index, altered, (first, pin))
        with self.assertRaises(ValueError):
            study.schedule(self.index, self.cfg, (more, study.digest(study.encode(more))))

    def test_no_further_assignments(self):
        with self.assertRaises(ValueError):
            study.schedule(self.index, self.cfg, (self.plan, self.pin))

    def test_wrong_configurations(self):
        for key, value in [('systems', []), ('systems', self.cfg['systems'] * 2), ('only', []),
                           ('only', ['other']), ('marks', [4, 4]), ('marks', [True, 2]),
                           ('marks', [5, 1]), ('purpose', 'other'), ('seed', ' '),
                           ('resamples', -1), ('protocol', ''), ('unknown', 'oops')]:
            bad = dict(self.cfg, **{key: value})
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                study.schedule(self.index, bad)

    def test_index_validation(self):
        for key, value in [('id', 'first'), ('level', 10), ('source', ''), ('public_sha256', 'h')]:
            bad = deepcopy(self.index)
            bad['tasks'][1][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                study.schedule(bad, self.cfg)

    def test_tampered_assignments_and_journal(self):
        wrong = deepcopy(self.plan)
        wrong['assignments'].reverse()
        with self.assertRaises(ValueError):
            study.verify_plan(wrong)
        for key, value in [('receipt_sha256', self.book['rows'][1]['receipt_sha256']),
                           ('repeat', True), ('public_sha256', fingerprint('other')),
                           ('submission_sha256', None), ('points', ['pass', 'pass', 'unknown']),
                           ('points', ['pass']), ('points', ['fail', 'unknown', 'other']),
                           ('end', 'pending'), ('system', 'unknown')]:
            book = deepcopy(self.book)
            book['rows'][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                study.report(self.plan, self.pin, book)
        for rows in (self.book['rows'][:-1], self.book['rows'] + [self.book['rows'][0]]):
            with self.assertRaises(ValueError):
                study.report(self.plan, self.pin, dict(self.book, rows=rows))
        with self.assertRaises(ValueError):
            study.report(self.plan, fingerprint('other'), self.book)

    def test_timeout_with_submission(self):
        row = self.book['rows'][0]
        row['end'] = 'timeout'
        totals = self.report()['systems'][row['system']]['total']
        self.assertEqual(totals['timed_and_graded'], 1)
        self.assertEqual(totals['assigned'], totals['passed'])

    def test_missing_records_are_not_errors(self):
        for state in ('technical', 'cancelled', 'timeout'):
            row = self.book['rows'][0]
            row.update(end=state, points=[], reason='No reliable score')
            summary = self.report()
            self.assertFalse(summary['complete'])
            self.assertTrue(summary['descriptive_only'])
            self.assertEqual(summary['outside_common'], [row['task']])
            totals = summary['systems'][row['system']]['total']
            self.assertEqual(totals['missing'], 1)
            self.assertLess(totals['possible_pct'][0], 100)
            self.assertEqual(totals['possible_pct'][1], 100)
            self.assertEqual(totals['success_pct'], 100)
            self.assertEqual(summary['systems']['two']['common_total']['graded'], 12)

    def test_early_stop(self):
        self.cfg['purpose'] = 'confirm'
        self.plan, self.pin, self.book = make(self.index, self.cfg)
        self.book['status'] = 'stopped'
        self.assertTrue(self.report()['descriptive_only'])
        self.book = study.template(self.plan, self.pin)
        self.assertEqual(self.report()['graded'], 0)
        self.assertIsNone(self.report()['edges'][0]['estimate'])
        self.book['status'] = 'closed'
        with self.assertRaises(ValueError):
            self.report()

    def test_resource_limits_are_separate(self):
        for row in self.book['rows']:
            if row['task'] == 'third':
                row['points'] = ['limit'] * 3
        first = self.report()['edges'][0]
        self.assertEqual(first['estimate']['gap_pp'], [33.333333, 33.333333])
        self.assertEqual(first['limits_uncertain']['gap_pp'], [0, 33.333333])
        self.assertEqual(self.report()['systems']['two']['total']['limited'], 2)

    def test_shared_source_removed_on_both_sides(self):
        for row in self.book['rows']:
            if row['task'] == 'first':
                row['points'] = ['fail'] * 3
        first = self.report()['edges'][0]
        self.assertEqual(first['estimate']['gap_pp'], [-50, -50])
        self.assertEqual(first['without_source']['a']['gap_pp'], [0, 0])

    def test_missing_task_excludes_whole_pair(self):
        self.cfg['only'] = ['first', 'second', 'seventh']
        result = study.report(*make(self.index, self.cfg))
        self.assertEqual(len(result['unassigned']), 4)
        self.assertTrue(result['complete'])
        self.assertFalse(result['all_tasks_covered'])
        self.assertTrue(all(row['estimate'] is None for row in result['edges']))

    def test_resampling_reproduces(self):
        self.cfg['resamples'] = 200
        a = study.report(*make(self.index, self.cfg))
        b = study.report(*make(self.index, self.cfg))
        self.assertEqual(a, b)
        row = a['edges'][0]['resampling']
        self.assertEqual(row['sources'], 4)
        self.assertEqual(row['lower'], {'earlier_pct': 100, 'gap_pp': 0})


class Arithmetic(unittest.TestCase):
    def test_compare_to_brute_force(self):
        for left in itertools.product(range(3), repeat=2):
            for right in itertools.product(range(3), repeat=3):
                wins = sum((1 if x > y else 0.5 if x == y else 0) for x in left for y in right)
                self.assertAlmostEqual(study.superiority(left, right), wins / 6)

    def test_streak_matches_all_completions(self):
        for seq in itertools.product(('pass', 'fail', 'unknown', 'limit'), repeat=4):
            for limits in (False, True):
                missing = ('unknown', 'limit') if limits else ('unknown',)
                choices = [('pass', 'fail') if s in missing else (s,) for s in seq]
                runs = [sum(all(item == 'pass' for item in row[i:]) for i in range(len(row)))
                        for row in itertools.product(*choices)]
                self.assertEqual(study.streak(seq, False, limits), min(runs))
                self.assertEqual(study.streak(seq, True, limits), max(runs))
