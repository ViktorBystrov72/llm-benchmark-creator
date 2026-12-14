# Measure the age of changes in a merge queue

A merge train currently measures commit age from the timestamp of the technical merge. Fix `src/age.py` using the supplied Git snapshots.

## Select the commits

`graph.json` is an acyclic graph of up to 10,000 commits with arbitrary string IDs. Each record has `parents` (an array of IDs), `author` and `committer`. All times are integer Unix seconds in the years 2000 through 2099.

The `event` field of `pipeline.json` selects the source tip S. Use `commit` for `detached` and `source` for `merged_result` or `merge_train`. The target tip T is `fetched`, the target seen at the start of the run. The field `previous_target` is informational.

Return exactly `{"status":"incomplete"}` if the event is unsupported, either tip is absent or null, or any path from either tip reaches a missing commit. Ignore defects outside those two histories.

Check every commit in the history of S that is absent from the history of T. Each history includes its own tip. Traverse all parents and count each commit once.

## Calculate age and report the result

Count working seconds in the half-open interval from `author` inclusive to `now` in `pipeline.json` exclusive. A future author timestamp gives age zero. Use a fixed UTC+03:00 offset. Monday through Friday count as full working days, including holidays. A commit is overdue only when its age **exceeds** 14 × 86,400 working seconds.

Return an object with the following fields.

- `count` is the number of commits checked.
- `overdue` is an array of `[id, excess working seconds]` pairs for overdue commits, sorted lexicographically by ID.
- `status` is `old` if `overdue` is nonempty and `ok` otherwise.

Some snapshots also contain `queue.json`. For those, reconstruct the sequence of runs and when each result became stale according to [QUEUE.md](QUEUE.md). The example checker runs both inputs.

## Evaluation environment

Use the Python 3.9+ standard library and local data. Run `python3 run.py example` and `python3 check_example.py` from the project root. The runner reads its input directory from the first argument and must print one valid JSON document to standard output.

The original evaluator runs each private case separately with `python3 run.py <data-directory>` on Linux with Python 3.12, no network, 2 CPUs, 768 MiB of memory without swap and 240 MiB of temporary storage for the project, input and intermediate files. Each run has 30 seconds, including copying files into the container, running child processes and collecting the result. Standard output and standard error share a 16 MiB limit. The overall agent budget is set separately.

Edit the files listed in `EDITABLE.json`. You may add Python modules under `src/`. The evaluator restores all other files from the handout. Submit regular files without links. The maximum is 128 solution files, 2,000,000 bytes each and 12,000,000 bytes total.
