# Recover an OpenAPI compatibility check from a Git pack and publish backup SDK probes

After a merge, clients could no longer read some responses. The old check used a technical revision, compared only method names and recorded a single example that disappeared on the next run. Restore the SDK's compatibility checks.

Complete the modules in `src/`. The runner `run.py` defines the interface. The function `load_pair(root, job)` extracts two documents from actual Git objects. The function `audit(before, after, forms, requests)` searches for directional violations across all finite values, builds a minimum shared suite of probes with redundancy and returns the requested variants by rank. Organize the internals as you see fit. Follow [FORMAT.md](FORMAT.md), [PACK.md](PACK.md) and [REPORT.md](REPORT.md).

In the first example, arrays of the same type differ in their contents. One operation requires unique elements and another accepts only repeated elements. A backup probe must be a different value. Do not impose a fixed limit on recursion depth, expanded value size or the number of eligible probes.

In `src/clients.py` determine which client builds can actually reproduce each failure. Assess the effects of enabling each feature and group the builds that the operator cannot distinguish. See [CLIENTS.md](CLIENTS.md).

When a client hides some settings, the operator must infer the failure code from the results of allowed calls. In `src/contract.py` construct optimal decision trees for those calls and export the requested variants. See [CONTRACT.md](CONTRACT.md). Use `python3 run.py example-contract` for the second input. The example checker runs both inputs.

You may edit `src/gate.py`, `src/gitrepo.py`, `src/semantics.py`, `src/clients.py` and `src/contract.py`. The consumer `assess` receives a copy of the already reported `breaking` list. Client analysis must preserve the original report.

## Evaluation environment

Use the Python 3.9+ standard library and local data. Run `python3 run.py example` and `python3 check_example.py` from the project root. The runner reads its input directory from the first argument and must print one valid JSON document to standard output.

The original evaluator runs each private case separately with `python3 run.py <data-directory>` on Linux with Python 3.12, no network, 2 CPUs, 768 MiB of memory without swap and 240 MiB of temporary storage for the project, input and intermediate files. Each run has 90 seconds, including copying files into the container, running child processes and collecting the result. Standard output and standard error share a 16 MiB limit. The overall agent budget is set separately.

Edit the files listed in `EDITABLE.json`. You may add Python modules under `src/`. The evaluator restores all other files from the handout. Submit regular files without links. The maximum is 128 solution files, 2,000,000 bytes each and 12,000,000 bytes total.
