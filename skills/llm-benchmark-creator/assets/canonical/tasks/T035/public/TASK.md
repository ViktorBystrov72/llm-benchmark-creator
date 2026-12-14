# Merge old and new Trino counter names during an exporter upgrade

Several panels went blank after a JMX agent upgrade. The old and new names of the same counter may appear together during the transition. Recover one current value per series without double counting.

Update `src/panels.py`. See [FORMAT.md](FORMAT.md) for the input and selection rules.

## Evaluation environment

Use the Python 3.9+ standard library and local data. Run `python3 run.py example` and `python3 check_example.py` from the project root. The runner reads its input directory from the first argument and must print one valid JSON document to standard output.

The original evaluator runs each private case separately with `python3 run.py <data-directory>` on Linux with Python 3.12, no network, 2 CPUs, 768 MiB of memory without swap and 240 MiB of temporary storage for the project, input and intermediate files. Each run has 55 seconds, including copying files into the container, running child processes and collecting the result. Standard output and standard error share a 16 MiB limit. The overall agent budget is set separately.

Edit the files listed in `EDITABLE.json`. You may add Python modules under `src/`. The evaluator restores all other files from the handout. Submit regular files without links. The maximum is 128 solution files, 2,000,000 bytes each and 12,000,000 bytes total.
