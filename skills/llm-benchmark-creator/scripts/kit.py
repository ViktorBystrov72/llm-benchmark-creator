#!/usr/bin/env python3
"""Prepare and distribute tasks offline without executing attachments or calling models."""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path

SCHEMA = 1
CANONICAL = ('Easy=20', 'Medium=20', 'Above average=20', 'Hard=20',
             'Very hard=15', 'Nearly impossible=5')
TEMPLATE = '[[FILL IN]]'
# Identify the exact v2.1 marker in older drafts without shipping its localized text.
V21_TEMPLATE_SHA256 = 'f934b9c93d5339a261c022b41e231a5c7e3d4a1288793fbc6e1b13f703b36cdf'
META = ('source', 'request', 'action', 'outcome', 'evidence', 'adaptation',
        'area', 'difficulty', 'method', 'limitations', 'controls')
RULE = ('rule', 'basis_file', 'quote', 'case_file', 'expected', 'counterexample', 'observation')
RESERVED = {'__pycache__', '__macosx'}
SECRET = re.compile(rb'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|'
                    rb'(?:^|[\s"\x27])(?:sk-[a-zA-Z0-9_-]{28,}|gh[pousr]_[A-Za-z0-9]{30,})|'
                    rb'(?:/Users/|/home/)[^/\r\n ]+/|[a-zA-Z]:\\Users\\[^\\\r\n]+\\', re.M)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), 'Duplicate JSON key')
    return obj


def read(data, name):
    try:
        obj = json.loads(data.decode(), object_pairs_hook=unique)
        encode(obj)
        return obj
    except (UnicodeError, ValueError) as error:
        raise ValueError('Invalid JSON in ' + name) from error


def safe(path):
    for part in path.parts:
        require(not re.search(r'[\x00-\x1f\x7f\\:*?"<>|]', part)
                and not part.startswith('.') and not part.endswith((' ', '.'))
                and part.casefold() not in RESERVED
                and not part.lower().endswith(('.pyc', '.p12', '.key'))
                and not re.fullmatch(r'(?i)(?:con|nul|prn|aux|com\d|lpt\d)(?:\..*)?', part),
                'Reserved or non-portable path ' + str(path))


def tree(root):
    """Read regular files only and package the exact bytes reviewed."""
    require(root.is_dir() and not root.is_symlink(), 'Expected a separate directory at ' + str(root))
    files, names = {}, set()

    # Report unreadable subdirectories rather than silently skipping them.
    def walk(folder):
        for child in sorted(folder.iterdir()):
            yield child
            if stat.S_ISDIR(child.lstat().st_mode):
                yield from walk(child)

    for p in walk(root):
        rel = p.relative_to(root)
        safe(rel)
        key = unicodedata.normalize('NFC', rel.as_posix()).casefold()
        require(key not in names, 'File names collide after normalization at ' + str(rel))
        names.add(key)
        st = p.lstat()
        require(not (getattr(st, 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0)),
                'Filesystem redirection detected at ' + str(rel))
        if stat.S_ISDIR(st.st_mode):
            continue
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, 'Link or special file at ' + str(rel))
        files[rel.as_posix()] = p.read_bytes()
    return files


def has_template(data):
    if b'[[' not in data:
        return False
    if TEMPLATE.encode() in data:
        return True
    markers = re.finditer(rb'\[\[[^\[\]\r\n]{1,64}\]\]', data)
    return any(sha(item[0]) == V21_TEMPLATE_SHA256 for item in markers)


def nonempty(obj, keys, name):
    require(type(obj) is dict, 'Expected an object in ' + name)
    for key in keys:
        value = obj.get(key)
        require(type(value) is str and value.strip() and not has_template(value.encode()),
                f'Fill in {key} in {name}')


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(data)


def initialize(root, args):
    require(args.name.strip() and args.version.strip(), 'Provide a name and a version')
    plan = dict(schema=SCHEMA, name=args.name, version=args.version, levels=[])
    labels = set()
    cursor = 1
    levels = CANONICAL if args.canonical else args.level
    for entry in levels:
        label, sep, count = entry.rpartition('=')
        label = label.strip()
        require(label and sep and label.casefold() not in labels and count.isdecimal()
                and 1 <= int(count) <= 10000, 'Use unique levels in Label=count form with 1 to 10000 tasks per level')
        labels.add(label.casefold())
        end = cursor + int(count)
        plan['levels'].append(dict(label=label, count=int(count),
                                   ids=[f'T{i:03d}' for i in range(cursor, end)]))
        cursor = end
    root.mkdir(mode=0o700)
    write(root/'suite.json', encode(plan))
    for level in plan['levels']:
        for key in level['ids']:
            card = dict.fromkeys(('source_id', *META), '')
            card.update(reference='reference.md', criteria=[dict.fromkeys(RULE, '')])
            write(root/'private'/(key+'.json'), encode(card))
            for filename in ('public/TASK.md', 'judge/README.md', 'judge/reference.md', 'judge/cases/01.md'):
                write(root/'tasks'/key/filename, (TEMPLATE+'\n').encode())
    print(f'Created {cursor-1} cards. Complete private/ and both parts of tasks/.')


def inspect(root, locked):
    files = tree(root)
    plan = read(files['suite.json'], 'suite.json')
    nonempty(plan, ('name', 'version'), 'suite.json')
    require(type(plan['schema']) is int and plan['schema'] == SCHEMA
            and type(plan['levels']) is list and plan['levels'], 'Unknown schema or missing levels')
    ids, groups = [], set()
    for group in plan['levels']:
        nonempty(group, ('label',), 'levels')
        label = group['label'].strip().casefold()
        require(label not in groups and type(group['ids']) is list and type(group['count']) is int
                and len(group['ids']) == group['count'] > 0, 'Duplicate level or incorrect task count for ' + label)
        groups.add(label)
        ids.extend(group['ids'])
    require(all(type(x) is str and re.fullmatch('T[0-9]{3,}', x) for x in ids)
            and len(set(ids)) == len(ids), 'Invalid or duplicate task ID')
    review = dict(schema=SCHEMA, suite=sha(files['suite.json']), tasks={})
    allowed = {'suite.json', 'review.json'}
    participants = {}
    prompts = {}
    folders = {}
    for path, body in files.items():
        parts = path.split('/', 3)
        if len(parts) == 4 and parts[0] == 'tasks':
            folders.setdefault((parts[1], parts[2]), {})[parts[3]] = body
    for key in ids:
        src = 'private/' + key + '.json'
        card = read(files[src], src)
        nonempty(card, (*META, 'reference'), src)
        if 'source_id' in card:
            nonempty(card, ('source_id',), src)
            require(card['source_id'] == card['source_id'].strip(),
                    'Remove leading and trailing spaces from source_id in ' + src)
        allowed.add(src)
        views = {}
        for part in ('public', 'judge'):
            prefix = 'tasks/' + key + '/' + part + '/'
            view = folders.get((key, part), {})
            for name, body in view.items():
                require(not has_template(body), 'Unfilled template in ' + prefix + name)
                allowed.add(prefix + name)
            views[part] = view
        public, judge = views['public'], views['judge']
        require(public['TASK.md'].decode().strip() and judge['README.md'].decode().strip()
                and judge[card['reference']].strip() and card['reference'] != 'README.md',
                'Incomplete task ' + key)
        require(type(card['criteria']) is list and card['criteria'], 'Missing criteria for ' + key)
        private_inputs = set()
        for i, rule in enumerate(card['criteria'], 1):
            nonempty(rule, RULE, f'{key} / {i}')
            require(rule['quote'] in public[rule['basis_file']].decode(),
                    f'The quote for criterion {i} of {key} is missing from the handout')
            case = rule['case_file']
            require(case not in (card['reference'], 'README.md') and judge[case].strip(),
                    f'Criterion {i} of {key} needs a separate private case')
            private_inputs.add(case)
        for name, content in public.items():
            require(not SECRET.search(content) and not SECRET.search(name.encode())
                    and not any(p.casefold() in {'judge', 'private', 'provenance.md', 'review.json',
                                                'owner.zip', 'suite.json', 'sha256sums'}
                                for p in Path(name).parts), 'Check for private data in ' + key + '/' + name)
        ph = {n: sha(b) for n, b in public.items()}
        jh = {n: sha(b) for n, b in judge.items()}
        identity = sha(encode(ph))
        require(identity not in prompts, f'Identical handouts for {key} and {prompts.get(identity)}')
        prompts[identity] = key
        review['tasks'][key] = dict(card=sha(files[src]), public=ph, judge=jh,
                                     protected=sorted(private_inputs | {card['reference']}))
        participants[key] = public
    require(not (files.keys()-allowed), 'Unexpected files — ' + ', '.join(sorted(files.keys()-allowed)[:5]))
    exposed = {digest for row in review['tasks'].values() for digest in row['public'].values()}
    require(review['suite'] not in exposed, 'A handout contains a copy of the suite manifest')
    for key, entry in review['tasks'].items():
        require(entry['card'] not in exposed, 'A handout contains a private card for ' + key)
        for path, digest in entry['judge'].items():
            require(digest not in exposed, 'A private file matches a handout file at ' + key + '/' + path)
    if locked:
        require(files['review.json'] == encode(review), 'File list or digest changed. Review the handout and update review.json.')
    return files, review, participants


def bundles(files, participants):
    yield 'owner.zip', files
    for key, data in participants.items():
        yield key + '.zip', data


def archive(items):
    result = io.BytesIO()
    with zipfile.ZipFile(result, 'w') as arc:
        for key, content in sorted(items.items()):
            info = zipfile.ZipInfo(key, (2000, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            arc.writestr(info, content, compress_type=zipfile.ZIP_STORED)
    return result.getvalue()


def index(files, participants):
    """Keep source locations, task descriptions and answers out of the study index."""
    rows = []
    plan = read(files['suite.json'], 'suite.json')
    for level, group in enumerate(plan['levels'], 1):
        for key in group['ids']:
            path = 'private/' + key + '.json'
            card = read(files[path], path)
            nonempty(card, ('source_id',), path)
            require(card['area'] == card['area'].strip(), 'Check for leading or trailing spaces in area in ' + path)
            rows.append(dict(id=key, level=level, source=card['source_id'], area=card['area'],
                             public_sha256=sha(archive(participants[key]))))
    return dict(suite_sha256=sha(files['review.json']), tasks=rows)


def publish(root, dest, build):
    require(not dest.exists() and not dest.is_symlink() and dest.parent.is_dir()
            and root.resolve() not in dest.resolve().parents, 'Choose a new directory outside the source suite')
    temp = Path(tempfile.mkdtemp(dir=str(dest.parent), prefix='.kit-'))
    try:
        build(temp)
        require(not dest.exists() and not dest.is_symlink(), 'Destination already exists')
        temp.rename(dest)
    finally:
        if temp.exists():
            shutil.rmtree(temp)


def package(temp, files, participants):
    for name, items in bundles(files, participants):
        write(temp/name, archive(items))
    write(temp/'SHA256SUMS', sums(temp, files, participants))
    verify(temp, files, participants)


def give(temp, items):
    for key, content in items.items():
        write(temp/key, content)
    require(tree(temp) == items, 'Exported files differ from the handout')


def sums(folder, files, participants):
    return ''.join(sha((folder/name).read_bytes())+'  '+name+'\n'
                   for name, _ in bundles(files, participants)).encode()


def verify(dest, files, participants):
    require(dest.is_dir() and not dest.is_symlink(), 'Specify the release directory')
    names = {n for n, _ in bundles(files, participants)} | {'SHA256SUMS'}
    require({p.name for p in dest.iterdir()} == names and all(
            p.is_file() and not p.is_symlink() and p.stat().st_nlink == 1 for p in dest.iterdir()),
            'Release contains unexpected files or is incomplete')
    require((dest/'SHA256SUMS').read_bytes() == sums(dest, files, participants), 'ZIP checksums do not match')
    for name, items in bundles(files, participants):
        require((dest/name).read_bytes() == archive(items), 'Incorrect contents in ' + name)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    verbs = cli.add_subparsers(dest='verb', required=True)
    for verb, help_text in [('init', 'Create a blank suite'), ('scan', 'Generate a draft inventory'),
                            ('lock', 'Save a reviewed inventory'),
                            ('audit', 'Check the reviewed files'), ('pack', 'Build local archives'),
                            ('verify', 'Compare a release with its source files'),
                            ('give', 'Export one task to a new directory'),
                            ('index', 'Build a private index for a study plan')]:
        sub = verbs.add_parser(verb, help=help_text)
        sub.add_argument('root', type=Path)
        if verb == 'init':
            sub.add_argument('--name', required=True)
            sub.add_argument('--version', required=True)
            layout = sub.add_mutually_exclusive_group(required=True)
            layout.add_argument('--canonical', action='store_true',
                                help='Create 100 tasks in six groups of 20/20/20/20/15/5')
            layout.add_argument('--level', action='append', metavar='LABEL=COUNT',
                                help='Define custom levels. Repeat in increasing order of difficulty')
        if verb in ('scan', 'index'):
            sub.add_argument('--out', type=Path, help='New file outside the suite')
        if verb == 'lock':
            sub.add_argument('review', type=Path)
        if verb == 'give':
            sub.add_argument('task')
        if verb in ('pack', 'verify', 'give'):
            sub.add_argument('dest', type=Path)
    args = cli.parse_args()
    os.umask(0o077)
    if args.verb == 'init':
        initialize(args.root, args)
        return
    files, review, participants = inspect(args.root, args.verb not in ('scan', 'lock'))
    if args.verb == 'lock':
        require(args.review.is_file() and not args.review.is_symlink()
                and args.review.read_bytes() == encode(review), 'Check for changes since the inventory was generated')
        write(args.root/'review.json', encode(review))
        print('Saved the reviewed inventory. SHA-256', sha(encode(review)))
        return
    if args.verb in ('scan', 'index'):
        data = encode(review if args.verb == 'scan' else index(files, participants))
        if args.out:
            require(args.root.resolve() not in args.out.resolve().parents, 'Choose a path outside the suite')
            write(args.out, data)
        else:
            sys.stdout.buffer.write(data)
        return
    if args.verb == 'give':
        require(args.task in participants, 'Unknown task')
        items = participants[args.task]
        publish(args.root, args.dest, lambda d: give(d, items))
        print('Exported public files only. Archive SHA-256', sha(archive(items)))
        return
    if args.verb == 'pack':
        publish(args.root, args.dest, lambda d: package(d, files, participants))
    if args.verb == 'verify':
        verify(args.dest, files, participants)
    print(f'Verified the files and bytes of {len(participants)} tasks. Review content and feasibility separately.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, OverflowError) as exc:
        sys.exit('Check stopped — ' + str(exc))
