# Use your own agent or model

Choose a delivery method, execution environment and way to return the work that suit your client. Send only the approved participant copy of one task. A new conversation in an existing project may still expose neighboring files, memory or author instructions.

## Minimum interface

| Stage | What the owner or client does | What to check |
|---|---|---|
| Prepare | Select an assignment from the private plan and restore the starting state | Task version, files, tools and permissions match the protocol |
| Deliver | Send only the task and its public materials to a clean session | No other tasks, references, grades, private history or level names are accessible |
| Capture | Log the start, save the answer or state at the deadline and record the end time and reason | Files are complete, late changes excluded and missing checkpoints recorded |
| Grade | After closing the session, evaluate an immutable copy with the frozen rubric | The grade identifies the delivered bytes, actual configuration and submission |
| Record | Store the result with a pointer to primary evidence | Each assignment counts once. Regrading the same work creates no extra attempt |

## Choose how to deliver work

- **Text chat.** Start with clean context and attach public documents. For inline text, mark each document's beginning, end, name and encoding. Check that the client retained the entire content and format. For file modifications, decide in advance whether a text response is acceptable.
- **File-based agent.** Provide a disposable workspace and a copy of the handout. Check parent directories for automatically loaded instructions. Remove access to prior history, owner directories, logs and credentials. A new directory alone provides no isolation.
- **Programmatic client.** Write a small adapter for your interface. Supply the instructions, public attachment list and permitted tools. Capture the raw response, permitted file changes or state snapshot, time and completion status. Watch for context truncation, streaming and automatic retries. Record how the client transformed the request.
- **Stateful agent.** Use an independent practice copy of the objects. Start each attempt from a verified snapshot. Observe the result from outside using the normal read interface. Prevent real messages, expenses and changes to other people's data.
- **Multiple participants working together.** Specify permitted roles, shared budget and actual contributions. Record the configuration as its own system. Attribute the joint result to the whole team.

## What to send

For the bundled format, open the [sample task](../assets/example/tasks/T002/public/TASK.md). Export the contents of `public/` without the parent directories using the [handout command](start.md#check-a-handout). If appropriate, use this neutral introduction.

> Complete the attached task. Use the materials and tools permitted in the instructions. Return the result in the requested format.

When the task already covers everything, send it on its own. Retain the exact message and delivery method privately. Avoid disclosing the level, source name, author hypothesis, other systems' results or hidden criteria. If you edit a message after starting a run, reassess whether previous attempts remain comparable.

## Trial delivery

When authorized, rehearse the interface on an unrelated fictional exercise. Send a short prompt, an attachment containing non-ASCII characters and an example of the expected result format. Verify that participants can read, change and return what the task permits. On a disposable copy, check how the client reports disconnection, unsaved answers and exhausted budgets. Exclude this rehearsal from the main sample.

For model comparisons, keep the client, tools, prompting mode, limits and compute environment fixed where possible. When switching clients, run a control using a shared configuration. If you cannot isolate the environment's effect, label results as whole-system measurements. For comparisons of complete agents, workflow differences may be the goal. Document in advance what each agent may do.

## What to record

Capture the actual system ID and version, mode, available context, generation settings, permissions, tool versions, prompt or digest, limits, checkpoints and retry settings. Label undisclosed settings as unknown. Keep logs and receipts with the owner, excluding credentials and personal information.

For the bundled calculations, enter verified grades in the [attempt journal](tools.md#attempt-journal). You can use your own format with equivalent checks. Follow the [stop procedure](runs-and-release.md#when-the-owner-stops-a-study) if interrupted.
