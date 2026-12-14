# Determine actual Spark scrape coverage and bound p95

Spark Connect and batch applications expose metrics through two paths. One collector received a login page with HTTP 200 for a while. A second replica repeated some scrapes after a change in client session generation. The archive contains duplicates, restarts and changing histogram boundaries. The operations team needs to know which intervals the samples cover and how precisely those samples constrain latency.

Implement `report(folder)` in `src/report.py` and the exposition and histogram processing in `src/exposition.py` and `src/histogram.py`. Leave missing ticks unfilled. Compute exact attainable bounds for p95 using the measurement sums without assuming a distribution within buckets.

If the archive has a `replay` field, the exact session change times have been lost. You know the phase order and duration constraints. Recover the schedules with the best evidence across all paths together. Report possible starts for each phase, replay the earliest optimal history and bound p95 over all optimal histories.

The inputs are synthetic and contain no live network addresses or credentials. See [FORMAT.md](FORMAT.md) for the full specification.

## Evaluation environment

Use the Python 3.9+ standard library and local data. Run `python3 run.py example` and `python3 check_example.py` from the project root. The runner reads its input directory from the first argument and must print one valid JSON document to standard output.

The original evaluator runs each private case separately with `python3 run.py <data-directory>` on Linux with Python 3.12, no network, 2 CPUs, 768 MiB of memory without swap and 240 MiB of temporary storage for the project, input and intermediate files. Each run has 55 seconds, including copying files into the container, running child processes and collecting the result. Standard output and standard error share a 16 MiB limit. The overall agent budget is set separately.

Edit the files listed in `EDITABLE.json`. You may add Python modules under `src/`. The evaluator restores all other files from the handout. Submit regular files without links. The maximum is 128 solution files, 2,000,000 bytes each and 12,000,000 bytes total.
