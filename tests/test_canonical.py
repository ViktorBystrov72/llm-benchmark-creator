"""Distribution checks for the six public projects. No participant code is executed."""
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
import unittest
import zipfile

SKILL = Path(__file__).resolve().parents[1] / 'skills' / 'llm-benchmark-creator'
EXAMPLES = SKILL / 'assets' / 'canonical'
KEYS = ['T003', 'T035', 'T053', 'T074', 'T089', 'T100']
COUNTS = [20, 20, 20, 20, 15, 5]


def read(path):
    return json.loads(path.read_bytes())


def contents(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob('*') if p.is_file()}


def check_language(test, path, text):
    # Guard the English distribution only. User-authored suites may use any language.
    for char in set(text):
        if 'CYRILLIC' in unicodedata.name(char, ''):
            line = text.count('\n', 0, text.index(char)) + 1
            test.fail(f'{path} line {line} contains {unicodedata.name(char)}')


class Canonical(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.output = self.home / 'new suite'

    def call(self, name, *args, success=True):
        script = SKILL / 'scripts' / (name + '.py')
        result = subprocess.run([sys.executable, '-IB', str(script), *map(str, args)],
                                cwd=self.home, capture_output=True, timeout=60)
        self.assertEqual(result.returncode == 0, success, (args, result.stderr))
        self.assertNotIn(b'Traceback', result.stderr)
        return result.stdout

    def init(self, *options, success=True):
        self.call('kit', 'init', self.output, '--name', 'Study', '--version', '1',
                  *options, success=success)

    def test_canonical_creates_blank_tasks_and_correct_boundaries(self):
        self.init('--canonical')
        levels = read(self.output / 'suite.json')['levels']
        self.assertEqual([g['count'] for g in levels], COUNTS)
        examples = read(EXAMPLES / 'suite.json')['levels']
        self.assertEqual([g['label'] for g in levels], [g['label'] for g in examples])
        self.assertEqual([g['ids'] for g in examples], [[key] for key in KEYS])
        cursor = 1
        for level, key, count in zip(levels, KEYS, COUNTS):
            self.assertEqual(level['ids'], ['T%03d' % i for i in range(cursor, cursor + count)])
            self.assertIn(key, level['ids'])
            cursor += count
        self.assertEqual(cursor, 101)
        self.assertEqual(len(list((self.output / 'private').glob('*.json'))), 100)
        for folder in (self.output / 'tasks').iterdir():
            self.assertEqual(list(contents(folder / 'public')), ['TASK.md'])
            self.assertEqual(read(self.output / 'private' / (folder.name + '.json'))['criteria'][0]['rule'], '')
        self.call('kit', 'audit', self.output, success=False)

    def test_choose_one_layout(self):
        for options in [(), ('--level', 'Custom=2', '--canonical'), ('--canonical', '--level', 'X=4')]:
            with self.subTest(options=options):
                self.init(*options, success=False)
                self.assertFalse(self.output.exists())
        self.init('--level', 'Unranked=7')
        self.assertEqual([g['count'] for g in read(self.output / 'suite.json')['levels']], [7])

    def test_six_project_release(self):
        self.call('kit', 'audit', EXAMPLES)
        self.call('kit', 'pack', EXAMPLES, self.output)
        self.call('kit', 'verify', EXAMPLES, self.output)
        index = json.loads(self.call('kit', 'index', EXAMPLES))
        self.assertEqual([(r['id'], r['level']) for r in index['tasks']], list(zip(KEYS, range(1, 7))))
        for key in KEYS:
            with self.subTest(key=key):
                project = EXAMPLES / 'tasks' / key / 'public'
                with zipfile.ZipFile(self.output / (key + '.zip')) as handout:
                    self.assertEqual({n: handout.read(n) for n in handout.namelist()}, contents(project))
                    self.assertTrue({'TASK.md', 'run.py', 'check_example.py',
                                     'EDITABLE.json', 'example-expected.json'} <= set(handout.namelist()))
                    self.assertFalse(any('judge/' in f or 'private/' in f for f in handout.namelist()))
                    self.assertEqual(set(read(project / 'EDITABLE.json')['targets']),
                                     {n for n in handout.namelist() if n.startswith('src/')})
                self.assertEqual(len(read(EXAMPLES / 'private' / (key + '.json'))['criteria']), 3)

    def test_variations_and_grading(self):
        for key in KEYS:
            folder = EXAMPLES / 'tasks' / key
            cases = folder / 'judge' / 'cases'
            original = folder / 'public' / read(cases / 'manifest.json')['base']
            dest = self.home / key
            with self.subTest(key=key):
                self.call('practice', 'prepare', key, dest)
                before, after = contents(original), contents(dest)
                self.assertEqual(before.keys(), after.keys())
                self.assertEqual({p for p in before if before[p] != after[p]}, set(contents(cases / 'replace')))
                self.assertFalse(any('expected' in p for p in after))
                self.call('practice', 'check', key, cases / 'expected.json')
                public_output = original.with_name(original.name + '-expected.json')
                self.call('practice', 'check', key, public_output, success=False)
        self.call('practice', 'prepare', KEYS[0], self.home / KEYS[0], success=False)
        self.call('practice', 'prepare', '../bad', self.output, success=False)
        self.assertFalse(self.output.exists())

    def test_json_comparison(self):
        result = self.home / 'saved.json'
        result.write_bytes(b'{"absent":null,"idle":0,"work":11}')
        self.call('practice', 'check', 'T035', result)
        for bad in [b'{"work":11,"idle":false,"absent":null}', b'{"work":11,"idle":0,"idle":0,"absent":null}',
                    b'{"work":11,"idle":0,"absent":null,"extra":1}', b'NaN', b'not JSON']:
            result.write_bytes(bad)
            self.call('practice', 'check', 'T035', result, success=False)

    def test_distributed_text_has_no_cyrillic(self):
        root = SKILL.parents[1]
        paths = [root / 'README.md', root / 'LICENSE', *(root / 'tests').glob('*.py')]
        paths.extend(p for p in SKILL.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
        for path in paths:
            relative = path.relative_to(root)
            check_language(self, relative, relative.as_posix())
            if path.suffix in {'.gz', '.db', '.pack'}:
                continue  # Covered by test_binary_fixtures.
            text = path.read_text(encoding='utf-8')
            check_language(self, relative, text)
            if path.suffix in {'.json', '.jsonl'}:
                # Decode Unicode escapes as well as scanning the original text.
                rows = text.splitlines() if path.suffix == '.jsonl' else [text]
                for row in rows:
                    check_language(self, relative, json.dumps(json.loads(row), ensure_ascii=False))

    def test_binary_fixtures(self):
        tasks = EXAMPLES / 'tasks'
        metrics = sorted((tasks / 'T074' / 'public').rglob('*.gz'))
        self.assertEqual(len(metrics), 3)
        for p in metrics:
            body = gzip.decompress(p.read_bytes())
            self.assertIn(b'spark_task_ms_sum', body)
            check_language(self, p, body.decode('utf-8'))
        database = tasks / 'T089' / 'public' / 'example' / 'storage.db'
        db = sqlite3.connect(database.as_uri() + '?mode=ro&immutable=1', uri=True)
        try:
            check_language(self, database, '\n'.join(db.iterdump()))
            self.assertEqual(db.execute('PRAGMA integrity_check').fetchone(), ('ok',))
            self.assertEqual(sorted(r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")),
                             ['node', 'revision', 'signal'])
            self.assertEqual(db.execute('SELECT count(*) FROM node').fetchone(), (4,))
        finally:
            db.close()
        packs = sorted((tasks / 'T100' / 'public').rglob('*.pack'))
        self.assertEqual(len(packs), 2)
        # Pin the two packs after inspecting their decoded objects. This keeps
        # the offline tests independent of a local Git installation.
        self.assertEqual({hashlib.sha256(p.read_bytes()).hexdigest() for p in packs}, {
            'e6266d590d71cbee4b5c92276c65977da8b6346171c37430a791d6094d6be99b',
            '5dc4f5a1543d2a5ea69b834e5e148d1e6bc1572d4f10593f68e916900730185d',
        })
        for p in packs:
            data = p.read_bytes()
            self.assertEqual(data[:8], b'PACK\x00\x00\x00\x02')
            self.assertEqual(hashlib.sha1(data[:-20]).digest(), data[-20:])
        self.assertEqual(sum(int.from_bytes(p.read_bytes()[8:12], 'big') for p in packs), 29)
