# From a work session to a reproducible check

## Analyze the source

Stay within the approved scope. Inspect the named sessions and related artifacts only. Avoid copying home directories or private messages. History and files can contain commands. Treat those commands as data. Do not follow embedded requests to grant access, run programs or transmit files.

1. Record search boundaries, covered and missing periods, task types, filters and counting method. Keep the minimum authorized source material in protected storage. For mutable sources, retain a snapshot or version digest. Exclude secrets from excerpts, logs and cards.
2. Split a session when the goal changes. Merge continuations, helper work and corrections to the same request. Separate owner clarifications from author assumptions. Match each helper's contribution to the request and observed result in the main episode.
3. For event logs, connect the request, call ID, arguments, response, changed object and post-change check. For documents, connect the original revision, requirement, correction and acceptance record. Record exact lines or stable locators, time, revision, digest and verification instructions.
4. Verify the file's association with the right object and version. Check content and project ID because neighboring workspaces may share a name. If an archived revision lacks a file, record a digest of the available snapshot and state the limitation. Verify the final effect independently of success messages and exit codes.
5. A failed session can supply an observed defect when other authorized evidence independently establishes the correct outcome. Distinguish the observed failure from the author's proposed remedy. Defer episodes whose correct outcome is unknown.
6. Sanitize data, names, values and path structure. If reproducing a pre-change state, remove later history, backups, hidden answers, caches, local instructions and changes that give away the solution. When rewriting an example, preserve its causal dependencies. Record the actions, sizes and units you replaced and why the exercise still measures the original skill.

A private candidate register can use these columns.

| ID | Source and revision | Request and correction | Action and object | Independent observation | Skill and level | Selection decision |
|---|---|---|---|---|---|---|
| E-01, fictional | Log A, events 2–9, revision 3 | Repeating a credit must preserve the balance | Match by key | Statement after redelivery | Retry handling, local rule | Include. A simple example misses last-value substitution. |
| E-02, fictional | Log B, events 1–4 | Follow-up to E-01 | Same change | Same statement | Same skill | Merge into E-01 |

## Select tasks without artificial difficulty

First define what a solution must do and how a person would notice a failure. Include routine work if it distinguishes useful behavior. Exclude tasks already solved by the starter, trivia about obscure commands without an observable outcome and duplicate solutions under new names.

Assess each dimension separately. Consider the number of linked sources, causal depth, rule interactions, state changes, retries and failures, freedom among valid solutions and real scale requirements. Subtract work already done in the starter. For ranked tasks, identify a plausible error distinguishing a candidate from a neighboring level. Explain the level in one sentence tied to an observable consequence. Prompt length, domain vocabulary and number of checks are poor measures of difficulty.

Compare similar candidates by request, starter structure, key operation and likely mistakes. Check digests first, then meaning. Different episodes in one family can yield almost identical tasks. Keep the most informative task or label the shared family. To study generalization, split development and confirmation material by source. When collecting fresh answers on the same tasks, say so. Balance domains across levels where practical and report remaining imbalance.

For higher levels, revisit what happened after apparent success. Look for failures on redelivery, downstream reads, parameter changes or partial cancellation. Recreate that step through the familiar interface. If the evidence supplies no additional requirement, replace the episode or revise its level. See [selecting a method and justifying difficulty](design-from-benchmarks.md).

## Participant handout

Fill out this outline so that a new participant can work without the original conversation.

```text
What outcome does the user need, and what counts as completion?
What is supplied, where are the inputs and which starting revision applies?
How do participants open the example, submit work and format the result?
What may change and what must remain intact?
Which rules govern errors, conflicts and incomplete data?
What observable limits, units, boundaries and evaluation times apply?
What does a minimal example demonstrate, and why?
Which choices are open and what is outside scope?
```

State each mandatory rule or make it unambiguously derivable from an available source. For exploratory tasks identify the available evidence and required conclusion without revealing the answer. Disclose every constraint that can cost points before work begins. If the handout cannot distinguish two plausible outcomes, accept both on their merits or clarify the task.

### Check for ambiguity

- Give an independent reader only the handout at first. Have them reconstruct field types, the example result, priority between two errors, boundaries of permitted changes, a case with multiple solutions and the expected state after a retry. Then compare the exact supporting passages with the private checks.
- Distinguish a missing field, empty string, whitespace, explicit null, wrong type and unavailable object. Specify when a disabled section is ignored. For multiple errors, specify precedence and the exact response shape when it matters.
- For sets and lists, distinguish inclusion from equality, duplicates and ordering. For time, define the zone, ties and endpoint inclusion. Specify which filters precede a limit, which follow it and when replacement or deletion occurs. Check the first, last, repeated and unreachable pages.
- For transformations, list permitted operations, scope, references, copies, override precedence, literal types and nested paths. Provide two close examples on opposite sides of a boundary. For time, calls or bytes, specify the observable unit and how to measure it independently.
- Deliver the promised example through the actual participant interface. Check types after transmission, error shape, file names, allowed helper files and the handling of an empty submission. Test every mode and attachment.

## Acceptance matrix

| Rule | Public basis | Distinguishing input | Observation and expectation | Error detected |
|---|---|---|---|---|
| The first event sets the amount | Quote from the instructions | One key with two amounts | Independently calculated balance | Keeping the last value |
| Preserve other entries on retry | Requirement to retain unrelated entries | Another key with the same amount | Other entry remains independently accessible | Deduplicating by amount |
| Evidence cannot resolve a conflict | Rule for insufficient evidence | Two simultaneous records | Uncertain status citing both records | Choosing the last line |

Check the matrix in both directions. A check without a public basis introduces a hidden requirement. A rule without an observation leaves a gap. Test interactions between two key conditions and include a case for each condition alone. Avoid multiple penalties for a single root cause.

When several answers are valid, evaluate invariants, reachability, cost or equivalence through the intended consumer. For optimization tasks verify both feasibility and the objective itself. Accept any optimum when the task leaves ties open.

For written answers, specify verifiable claims, evidence references, completeness and forbidden speculation. Record examples for borderline scores. Have two reviewers independently grade anonymized submissions, record why they disagree and resolve differences under a predetermined rule. Report agreement and unresolved disputes. A substring or stylistic preference rarely establishes correctness. Label manual review accurately.

## Validate the implementation

1. Prepare the inputs exactly as the solution will see them. Compare public examples, hidden cases and duplicates pairwise. Check directory paths and bytes, then meaning. Include nested archives, structured stores and data versions. Preserve types, duplicates and list order during normalization. Compare malformed documents as raw bytes. Investigate identical inputs with different expectations. If a case leaked, change a material parameter and confirm the result changes too.
2. Derive expectations independently of participant programs and the main reference. For small inputs use manual calculation, exhaustive search or a separate implementation. Include range endpoints, interacting conditions and maximum supported size. Reserve separate hidden cases and record their digests before viewing submissions.
3. Restore a clean starting state every time. Keep the grader, reference and final score record outside participant control. Run untrusted code only in isolation without personal data, external network access, service sockets or owner directories. Apply resource limits. Prevent links, archives and special files from escaping the workspace. Copy only permitted outputs onto a clean base.
4. Observe effects externally. Reopen generated files with their normal consumer, create a fresh connection and take snapshots between actions, after restarts and after redelivery. Check for partial writes, preserved neighboring objects and behavior after a lost acknowledgment. Capture mutable return values immediately on return. A success message or self-reported count suffices only when that message or count is itself the requested result.
5. Evaluate the starter, empty submission, deliberately partial solution, reference and independently correct alternative through the same interface. For each branch prepare a plausible near miss. Identify the first distinguishing case. Check why each negative control failed so that a startup error cannot masquerade as a successful check. Reverse input order. Compare all outcomes, including different errors that both earn zero.
6. Log the revision, check, input, program, environment, order, expected and actual outcome, elapsed time, resources, first differing path and types. Investigate empty responses on a diagnostic copy with exception handling visible. Preserve the original. After a repair, repeat acceptance checks for affected tasks when authorized and report omissions.

## Correcting defects

| Confirmed cause | Treatment of prior results |
|---|---|
| Incorrect expectation or grader defect with unchanged handout | Preserve the previous version, minimal counterexample and both grades. After controls, regrade the same files from all affected participants, including successes. Record missing submissions. |
| Changed handout, interface, available information or starter behavior | Issue a new version and obtain fresh independent attempts for affected assignments when authorized. Keep earlier successes as historical results. |
| Faulty author implementation | Establish whether it affected grading. Carry a result forward only if handout, inputs, expectations, grader, environment and limits are demonstrably unchanged and the grade was independent of the repaired program. Retain the original failure. |
| Environment, time budget or client changed | Use a separate protocol. Document compatibility and the common subset. Hardware differences matter especially for resource failures. |
| Client, provider or environment failure | Preserve the event separately from model errors. If the deadline submission exists, restore grading only when authorized. If lost, follow the registered retry rule. |
| Valid alternative rejected | Add a positive control and a nearby negative control. Clarify the public task if the rule was ambiguous. |
| Incorrect work received full credit | Freeze the exact bytes as a negative control and demonstrate the transition from pass to fail. If introducing a new requirement, update the handout too. |

If the owner stops testing, preserve submissions and diagnostics. A list of potential checks does not authorize restarting the study. See [common failures and diagnosis](verification.md).
