# Task validation and disputed answers

## Before handing out a task

Map each required property to its public basis, observable evidence, accepted outcomes and a counterexample. Establish grounds for every rejection. Check the reverse mapping so that every important promise in the task is tested.

| Risk | Distinction to check | Test |
|---|---|---|
| Ambiguous instructions | Inclusion or equality, free or fixed order, rounding, units | Find two plausible interpretations and an input where their outputs differ |
| Missing data confused with empty values | Missing record, unknown value, whitespace, zero, wrong type, disabled mode | Test each documented branch and intersecting errors |
| Grading presentation | Required meaning versus representation | Accept two equivalent answers in different formats and reject a similar-looking incorrect one |
| Starter already solves the task | Initial state versus actual work | Run the unmodified starter and a plausible shortcut. Record the baseline score and observed effect |
| Precision lost in transit | In-memory representation versus delivered data | Read through the same interface and compare large numbers, signs, order, attachments, encoding, precision and types |
| Change exists only in a report | Requested action versus durable state | Reopen the result with its ordinary client, inspect adjacent objects and repeat the action |
| Operation order matters | Filtering before or after limits, conflict resolution, tied times | Use paired inputs where a mistake affects the last eligible row. Also test an empty result |
| Rare transition missing | Interruption, conflict, retry, recovery | Exercise different valid paths to a state and transitions after a failure. Check for partial writes |
| Unreliable reference | Exact answer, valid alternative, faulty assumption | Recompute a small input independently. For linked structures test depth, breadth and cycles separately |
| Cases disclose each other | Matching bytes, equivalent content or recognizable keys | Compare every public file with every private file, including embedded content and metadata. Change a material condition and predict the new outcome independently |
| Artificial difficulty | Substantive error versus grading bottleneck | Measure overhead, actual operations, resource headroom for valid solutions and the effect of concurrent load |

Inspect attachments in a restricted environment with limits on expanded size, nesting depth and object count. Reject paths escaping the extraction root, links and special files. Inspect notes, revision history, hidden sheets, comments, metadata and embedded objects. Quarantine material that cannot be safely parsed until it receives manual review.

## What should pass and fail

Accept the reference and an independently correct alternative. Try an empty submission, the starter and a partial solution with a predicted mistake. Also try repeating the public example or reporting success without taking action. Check the reason for each rejection. If a missing dependency prevents an incorrect program from starting, the rubric's ability to detect the intended error remains unknown.

For multiple valid solutions, check feasibility, the required effect and the objective function. For manual grading, preserve reviewer agreement and unresolved disputes. With multiple criteria, define mandatory conditions for full credit and how to award partial credit. Avoid counting dependent symptoms of one error as independent observations.

## Investigating a rejection

1. Match the assignment to the actual handout, grader version, receipt time, response digest and input digests. Reconstruct a clean copy. State diagnostic limits when material is missing.
2. Find the first substantive difference. Record the exact path, expected and observed values, their types and the public rule. Check whether all later failures have a common cause.
3. Verify the expectation independently and test the nearest correct alternative. Resolve format disputes through the interface that will actually consume the result.
4. Record the cause, affected tasks and responses, and the [appropriate form of retesting](authoring.md#correcting-defects). Add a regression control after repair. Preserve the original verdict separately.

### Why a program returned no output

First rule out a lost file, wrong directory, incomplete message, incompatible interface or truncation. Check whether an empty answer is allowed for this input. For authorized investigation, use a separate diagnostic copy that exposes the first exception or skipped action. Preserve the original submission and grading conditions. A modified reproduction can explain a failure but cannot earn additional credit.

### When an incorrect program fails both passes

An identical overall verdict can hide different causes. Compare every submission digest and input digest pair, including the expected reasons for rejection, in original and reverse order. Distinguish wrong answers, resource exhaustion and grader failures. For a mutable shared environment, start each case afresh. Compare several control submissions under similar load.

### Repeated grading failures

Keep every event, environment version and retry number. Check whether a result was recorded before the interruption. With identical submission, input, rubric, limits and environment, a technical grading retry belongs to the existing assignment. Count the submission once. Report a separate assessment when conditions differ. A change of environment can alter a resource-related outcome.

### Cost and time

Separate the participant's work budget, the execution limit for a submitted result and the time to grade the suite. Record measurements and units for each stage. Total queue duration cannot tell you how long a participant worked. Process termination alone cannot explain why it ended. When machines disagree, compare architecture, available resources, versions, inputs, outputs, concurrency and reference behavior.

## Release portability

Start with known correct work, then check an incorrect result and a missing result. After transfer, compare grades, imported data, rates, missing-answer indicators and assignment counts. Check for leftovers from the previous participant. Repeat the owner's commands in a clean folder and verify that single-task handouts contain no owner files. Include untested conditions in the report.
