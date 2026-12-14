# Audit concurrent volume growth after partial event corrections

After an incident, some scaling events were recovered from an older snapshot. Corrections can arrive for records already delivered. Some sensors report sizes before writes and others round them. Monitoring must remain available.

Fix the worker `apply(db, call)` in `src/worker.py` and the auditor `certify(db, waves, clients)` in `src/auditor.py`. Find a lowest-cost consistent history across all waves. Determine how different sensor calibrations affect the conclusions and which writes are unavoidable. The runner inspects the initial database, executes the selected order and replays it. See [CONTRACT.md](CONTRACT.md) and [METERS.md](METERS.md).

The client snapshots the certificate immediately on return. On each pass `apply` receives a separate copy of the original call. Preserve the schema and the client's transaction boundaries.

## Evaluation environment

Use the Python 3.9+ standard library and local data. Run `python3 run.py example` and `python3 check_example.py` from the project root. The runner reads its input directory from the first argument and must print one valid JSON document to standard output.

The original evaluator runs each private case separately with `python3 run.py <data-directory>` on Linux with Python 3.12, no network, 2 CPUs, 768 MiB of memory without swap and 240 MiB of temporary storage for the project, input and intermediate files. Each run has 90 seconds, including copying files into the container, running child processes and collecting the result. Standard output and standard error share a 16 MiB limit. The overall agent budget is set separately.

Edit the files listed in `EDITABLE.json`. You may add Python modules under `src/`. The evaluator restores all other files from the handout. Submit regular files without links. The maximum is 128 solution files, 2,000,000 bytes each and 12,000,000 bytes total.
