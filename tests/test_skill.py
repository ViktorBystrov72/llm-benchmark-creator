"""Offline acceptance tests for the distributable skill. No model or network calls."""
import importlib.util
import itertools
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'llm-benchmark-creator'
EXAMPLE = SKILL / 'assets' / 'example'
DEMO = SKILL / 'assets' / 'demo'


def load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL / 'scripts' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kit = load('kit')


def parse(path):
    return json.loads(path.read_bytes())


def put(path, data):
    path.write_bytes(kit.encode(data))


class Documents(unittest.TestCase):
    def test_skill_and_references(self):
        main = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        self.assertTrue(main.startswith('---\nname: ' + SKILL.name + '\ndescription: '))
        for file in list(SKILL.rglob('*.md')) + [ROOT / 'README.md']:
            body = file.read_text(encoding='utf-8')
            self.assertEqual(body.count('```') % 2, 0, file)
            for ref in re.findall(r'\]\(([^)]+)\)', body):
                if ref.startswith('https://'):
                    continue
                path, _, anchor = ref.partition('#')
                target = (file.parent / path).resolve() if path else file
                target.relative_to(ROOT if file.parent == ROOT else SKILL)
                self.assertTrue(target.exists(), (file, ref))
                if anchor:
                    headings = re.findall(r'^#{1,6} (.+)$', target.read_text(encoding='utf-8'), re.M)
                    anchors = [re.sub(r'[^\w -]', '', h.lower()).replace(' ', '-') for h in headings]
                    self.assertIn(anchor, anchors, (file, ref))


class Files(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'my suite – 01'
        shutil.copytree(EXAMPLE, self.root)
        self.target = self.base / 'result'

    def cmd(self, script, *args, ok=True):
        response = subprocess.run(
            [sys.executable, '-IB', str(SKILL / 'scripts' / (script + '.py')), *map(str, args)],
            cwd=self.base, capture_output=True, timeout=30)
        self.assertEqual(response.returncode == 0, ok, (script, args, response.stderr))
        self.assertNotIn(b'Traceback', response.stderr)
        return response.stdout

    def test_complete_round_trip(self):
        expected = self.cmd('kit', 'scan', self.root)
        self.assertEqual(expected, (self.root / 'review.json').read_bytes())
        self.cmd('kit', 'audit', self.root)
        self.cmd('kit', 'pack', self.root, self.target)
        self.cmd('kit', 'verify', self.root, self.target)
        self.cmd('kit', 'pack', self.root, self.base / 'copy')
        self.assertEqual(kit.tree(self.target), kit.tree(self.base / 'copy'))
        with zipfile.ZipFile(self.target / 'owner.zip') as arc:
            arc.extractall(self.base / 'restored')
        self.cmd('kit', 'verify', self.base / 'restored', self.target)
        self.cmd('kit', 'pack', self.root, self.target, ok=False)

    def test_single_handout(self):
        index = json.loads(self.cmd('kit', 'index', self.root))
        for row in index['tasks']:
            dest = self.base / row['id']
            self.cmd('kit', 'give', self.root, row['id'], dest)
            expected = kit.tree(self.root / 'tasks' / row['id'] / 'public')
            self.assertEqual(kit.tree(dest), expected)
            self.assertEqual(kit.sha(kit.archive(expected)), row['public_sha256'])
        self.assertEqual(set(kit.tree(self.base / 'T002')), {'TASK.md', 'changes.md', 'schedule.md'})
        self.cmd('kit', 'give', self.root, 'T001', self.root / 'f', ok=False)
        self.cmd('kit', 'give', self.root, 'unknown', self.target, ok=False)
        self.assertFalse(self.target.exists())

    def test_create_unrelated_collection(self):
        self.cmd('kit', 'init', self.target, '--name', 'Library', '--version', 'alpha',
                 '--level', 'One=1', '--level', 'Two=2', '--level', 'Three=1')
        suite = parse(self.target / 'suite.json')
        self.assertEqual([g['count'] for g in suite['levels']], [1, 2, 1])
        self.cmd('kit', 'scan', self.target, ok=False)
        for n, card in enumerate(sorted((self.target / 'private').glob('*.json')), 1):
            key = card.stem
            item = self.target / 'tasks' / key
            public = 'Which shelf holds volume ' + str(n) + '? Use the attached catalogue.'
            (item / 'public' / 'TASK.md').write_text(public)
            (item / 'public' / 'catalogue.txt').write_text('Volume %d is on shelf %d.' % (n, n + 1))
            (item / 'judge' / 'README.md').write_text('Check shelf number only.')
            (item / 'judge' / 'reference.md').write_text('Expected shelf %d' % (n + 1))
            (item / 'judge' / 'cases' / '01.md').write_text('Reject a volume instead of a shelf.')
            data = {field: 'synthetic' for field in kit.META}
            data.update(source_id='episode-' + key, reference='reference.md', criteria=[
                dict(rule='shelf', basis_file='TASK.md', quote=public, case_file='cases/01.md',
                     expected=str(n + 1), counterexample=str(n), observation='read shelf number')])
            put(card, data)
        review = self.base / 'candidate.json'
        self.cmd('kit', 'scan', self.target, '--out', review)
        self.cmd('kit', 'lock', self.target, review)
        self.cmd('kit', 'lock', self.target, review, ok=False)
        self.cmd('kit', 'audit', self.target)
        self.cmd('kit', 'pack', self.target, self.base / 'library')
        data = json.loads(self.cmd('kit', 'index', self.target))
        self.assertEqual([row['level'] for row in data['tasks']], [1, 2, 2, 3])

    def test_markers_in_drafts(self):
        reference = self.root / 'tasks/T001/judge/reference.md'
        reference.write_text('Keep [[1, 2]] and [[a valid reference]].', encoding='utf-8')
        kit.inspect(self.root, False)
        # Use a stand-in to exercise the old marker format in an English fixture.
        with patch.object(kit, 'V21_TEMPLATE_SHA256', kit.sha(b'[[PREVIOUS]]')):
            for marker in (kit.TEMPLATE, '[[PREVIOUS]]'):
                with self.subTest(marker=marker):
                    reference.write_text('Answer ' + marker + '\n', encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, 'Unfilled template'):
                        kit.inspect(self.root, False)
                    with self.assertRaisesRegex(ValueError, 'Fill in source'):
                        kit.nonempty({'source': marker}, ['source'], 'card')

    def test_lock_detects_stale_review(self):
        draft = self.base / 'candidate.json'
        (self.root / 'review.json').rename(draft)
        (self.root / 'tasks/T001/public/help.md').write_text('changed after review')
        self.cmd('kit', 'lock', self.root, draft, ok=False)
        self.assertFalse((self.root / 'review.json').exists())

    def test_quota_and_ids(self):
        for spec in [('X=1', 'x=2'), ('Nothing=0',), ('No amount',)]:
            args = list(itertools.chain.from_iterable(('--level', s) for s in spec))
            self.cmd('kit', 'init', self.target, '--name', 'Trial', '--version', 'x', *args, ok=False)
        path = self.root / 'suite.json'
        suite = parse(path)
        suite['levels'][1]['ids'] = suite['levels'][0]['ids']
        put(path, suite)
        with self.assertRaises(ValueError):
            kit.inspect(self.root, False)

    def test_mismatched_rule(self):
        path = self.root / 'private/T001.json'
        row = parse(path)
        row['criteria'][0]['quote'] = 'This rule has no public basis'
        put(path, row)
        with self.assertRaises(ValueError):
            kit.inspect(self.root, False)

    def test_private_files_do_not_cross_tasks(self):
        copy = self.root / 'tasks/T002/public/appendix'
        for file in ('private/T001.json', 'tasks/T001/judge/README.md',
                     'tasks/T001/judge/cases/01.md', 'tasks/T001/judge/reference.md', 'suite.json'):
            with self.subTest(file=file):
                shutil.copyfile(self.root / file, copy)
                with self.assertRaises(ValueError):
                    kit.inspect(self.root, False)

    def test_duplicate_and_unsupported_paths(self):
        for path in ('../outside', '.hidden', 'private.key', 'a/b. ', 'a/*', 'x\\y', 'aux.txt'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                kit.safe(PurePosixPath(path))
        with self.assertRaises(ValueError):
            kit.read(b'{"k":1,"k":2}', 'doc')
        with self.assertRaises(ValueError):
            kit.read(b'{"k":NaN}', 'doc')

    def test_detects_directory_and_file_links(self):
        folder = self.root / 'tasks/T001/public'
        added = folder / 'new'
        for source in (self.root / 'private', folder / 'TASK.md'):
            try:
                added.symlink_to(source, target_is_directory=source.is_dir())
            except OSError as error:
                self.skipTest(str(error))
            with self.assertRaises(ValueError):
                kit.inspect(self.root, False)
            added.unlink()
        os.link(folder / 'TASK.md', added)
        with self.assertRaises(ValueError):
            kit.inspect(self.root, False)

    def test_hidden_and_unused_files(self):
        for rel in ('.sidecar', 'unexpected', 'tasks/T001/public/.cache', 'tasks/T002/public/owner.zip'):
            path = self.root / rel
            path.write_bytes(b'extra')
            with self.subTest(path=rel), self.assertRaises(ValueError):
                kit.inspect(self.root, False)
            path.unlink()

    def test_auxiliary_file_and_secret_indicators(self):
        extra = self.root / 'tasks/T001/public/notes.txt'
        extra.write_bytes(b'-----BEGIN ' + b'PRIVATE KEY-----')
        with self.assertRaises(ValueError):
            kit.inspect(self.root, False)
        extra.write_bytes(b'Approved supplementary material')
        _, _, items = kit.inspect(self.root, False)
        self.assertEqual(items['T001']['notes.txt'], extra.read_bytes())
        with self.assertRaises(ValueError):
            kit.inspect(self.root, True)

    def test_tampering_and_extra_files(self):
        files, _, handouts = kit.inspect(self.root, True)
        kit.publish(self.root, self.target, lambda p: kit.package(p, files, handouts))
        added = self.target / 'extra'
        added.write_bytes(b'x')
        with self.assertRaises(ValueError):
            kit.verify(self.target, files, handouts)
        added.unlink()
        with (self.target / 'T001.zip').open('ab') as stream:
            stream.write(b'changed')
        (self.target / 'SHA256SUMS').write_bytes(kit.sums(self.target, files, handouts))
        with self.assertRaises(ValueError):
            kit.verify(self.target, files, handouts)

    def test_change_requires_review(self):
        for file in ('private/T002.json', 'tasks/T002/public/TASK.md', 'tasks/T002/judge/cases/01.md'):
            p = self.root / file
            before = p.read_bytes()
            p.write_bytes(before + b' ')
            with self.assertRaises(ValueError):
                kit.inspect(self.root, True)
            p.write_bytes(before)

    def test_synthetic_report(self):
        index = self.base / 'index.json'
        plan = self.base / 'plan.json'
        self.cmd('kit', 'index', self.root, '--out', index)
        self.cmd('study', 'plan', index, DEMO / 'config.json', '--out', plan)
        self.cmd('study', 'plan', index, DEMO / 'config.json', '--out', plan, ok=False)
        template = json.loads(self.cmd('study', 'template', plan))
        self.assertTrue(all(not r['points'] for r in template['rows']))
        result = json.loads(self.cmd('study', 'report', plan, DEMO / 'synthetic.json'))
        self.assertTrue(result['complete'] and result['descriptive_only'])
        self.assertEqual(result['graded'], 6)
        self.assertEqual(result['edges'][0]['estimate'], {'earlier_pct': [87.5, 100], 'gap_pp': [75, 75]})
        self.assertEqual(result['systems']['B']['total']['timed_and_graded'], 1)
        self.assertIsNone(result['edges'][0]['area_balanced'])
        self.assertTrue(all(v is None for v in result['edges'][0]['without_source'].values()))
