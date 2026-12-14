#!/usr/bin/env python3
"""Prepare a teaching variation or compare a saved JSON result. Never runs submissions."""
import argparse
import os
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kit

EXAMPLES = HERE.parent / 'assets' / 'canonical'


def variation(files, handouts, key):
    kit.require(key in handouts, 'Unknown example ID')
    prefix = 'tasks/' + key + '/judge/cases/'
    base = kit.read(files[prefix + 'manifest.json'], 'manifest.json')['base']
    kit.require(isinstance(base, str) and base.startswith('example') and '/' not in base,
                'Invalid base fixture')
    inputs = {name[len(base) + 1:]: data for name, data in handouts[key].items()
              if name.startswith(base + '/')}
    overlay = prefix + 'replace/'
    changes = {name[len(overlay):]: data for name, data in files.items() if name.startswith(overlay)}
    kit.require(changes and changes.keys() <= inputs.keys(), 'Invalid replacement paths')
    inputs.update(changes)
    return inputs, kit.read(files[prefix + 'expected.json'], 'expected.json')


def check(path, expected):
    info = path.lstat()
    kit.require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= 16 * 1024**2,
                'Use a regular, unlinked JSON file up to 16 MiB')
    actual = kit.read(path.read_bytes(), 'result.json')
    kit.require(kit.encode(actual) == kit.encode(expected), 'Result differs from the teaching case')
    print('Teaching case passed. This covers one input only.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name, label in [('prepare', 'Write the changed input to a new folder'),
                        ('check', 'Compare a saved answer to the expected result')]:
        command = commands.add_parser(name, help=label)
        command.add_argument('task', help='Example ID from the canonical collection')
        command.add_argument('path', type=Path, metavar='NEW_DIR' if name == 'prepare' else 'RESULT_JSON')
    args = parser.parse_args()
    os.umask(0o077)
    files, _, handouts = kit.inspect(EXAMPLES, True)
    inputs, expected = variation(files, handouts, args.task)
    if args.command == 'prepare':
        kit.publish(HERE.parent, args.path, lambda root: kit.give(root, inputs))
        print('Prepared input files only. Run your own work in an isolated environment.')
    else:
        check(args.path, expected)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, OverflowError) as exc:
        sys.exit('Practice check stopped — ' + str(exc))
