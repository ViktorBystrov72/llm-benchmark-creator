# Adapt research methods to your own tasks

Use published research for ideas about task design and verification. Draw actual task content from the owner's authorized material. Select a method, state what it reveals and record the limits of the adaptation. These links are references. The skill runs without connecting to the sites or downloading their datasets.

| Method and source | How to apply it to an episode | Evidence that it worked |
|---|---|---|
| [Terminal-Bench](https://github.com/harbor-framework/terminal-bench/releases/tag/v4.1.0) · regrading | Freeze versions of the handout, checks and submission. After fixing a grader with the handout unchanged, reassess the same work. | Save both verdicts on identical bytes and a minimal explanation of the difference. |
| [FrontierCode](https://cognition.com/blog/frontier-code-2.0) · existing projects | Restore the earlier state and the consumer's interface. Describe the goal and compatibility obligations. | An alternative correct implementation passes. A partial fix passes a basic example and fails a meaningful property in the real workflow. |
| [AutomationBench](https://github.com/zapier/AutomationBench) · state across systems | Reproduce the necessary workflow in isolation. Observe every affected object before and after execution, retries and lost acknowledgments. | Measure real changes and preservation of neighboring data independently of the participant's report. |
| [AA-Briefcase](https://huggingface.co/datasets/ArtificialAnalysis/AA-Briefcase-Lite) · distributed sources | Supply documents in their natural working form. State the goal and available materials. Leave dependency discovery to the participant. | Every required conclusion has supporting evidence in the handout. Omitting a source changes a testable conclusion. |
| [GDP.pdf](https://surgehq.ai/benchmarks/gdp-pdf) · verifiable claims | Break the result into independent properties and define which ones are required for full credit. | Show overall success and the reason for failure. Avoid multiplying penalties for a single incorrect assumption. |
| [AA-Omniscience](https://huggingface.co/datasets/ArtificialAnalysis/AA-Omniscience-Public-v1.1) · limits of knowledge | When the work permits uncertainty, distinguish established facts from insufficient evidence. | Similar inputs expose both unsupported certainty and unnecessary abstention when sufficient evidence exists. |
| [HLE-Diamond](https://lastexam.ai/blog/hle-diamond) · independent review | Ask a domain expert to reconstruct a solution from the handout. Preserve alternative interpretations. | Resolve disagreements through a public clarification or a broader set of accepted results. |
| [CritPt](https://critpt.com/) · evaluating a difficult subset | Identify tasks with several dependent inferences. Use fresh observations for confirmation after selection. | Separate the final result, intermediate evidence and independent verification. |
| [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science/blob/v0.1.0/REVIEWING.md) · reproducible domain results | Preserve essential format, process and scale characteristics. Use an independent small calculation and the normal reader for the result. | The consumer opens the artifact and extracts the required values. Precision, units and tolerance are known. |

## Justify difficulty

Write down what the participant must discover or change. For similar cards compare independent sources, causal dependencies, competing constraints, recovery after errors and the required output. Avoid adding these features into a universal score. Identify the first step where a plausible simplification produces the wrong result.

In a fictional schedule, one task might require applying a confirmed change. Another might require comparing conflicting documents and leaving an unresolved question open. If the starting files already contain the answer, remove the hint or choose a different episode. After accounting for the work done by the starter, the second task may be easier than the first.

Treat the initial ranking as expert judgment. Confirm it with [comparable observations](difficulty-validation.md). When real tasks differ in kind but evidence about their relative difficulty is missing, group them by skill and explain this in the report.
