# Subworkflows, orchestration and error handling

## Subworkflows

Split big workflows into reusable pieces (for example "send formatted Slack alert" or "summarize document").

**Child workflow**
- Trigger: **When Executed by Another Workflow** (`n8n-nodes-base.executeWorkflowTrigger`).
  Define input fields (e.g. `text: string`, `channel: string`) so callers and AI agents know the contract.
- The child's **last node's output** is returned to the caller.

**Parent workflow**
- **Execute Workflow** node (`n8n-nodes-base.executeWorkflow`): choose the child from the list
  (or by ID), map inputs, and choose *Wait for sub-workflow completion* (on by default; off = fire-and-forget).
- Mode "Run once for each item" vs "once with all items" controls how many child executions you get.

**As an AI tool**: attach **Call n8n Workflow Tool** (`@n8n/n8n-nodes-langchain.toolWorkflow`) to an
AI Agent. Give it a name and a description that says when to use it. Inputs can be filled by the model
via `$fromAI()`. This is how the course builds multi-agent orchestration: a manager agent
whose tools are specialist agents/workflows.

Benefits: reuse, smaller canvases, separate permissions, and independent testing (pin input data on the child trigger).

## Error handling and retries

Per node (Settings tab):
- **Retry On Fail**: suits flaky APIs and rate limits (`maxTries` 3–5, `waitBetweenTries` 1000–5000 ms).
- **On Error**:
  - *Stop Workflow* (default)
  - *Continue* (regular output): skip failures silently, which is rarely what you want
  - *Continue (using error output)*: adds an error branch so you can log to a Sheet, alert Slack,
    or fall back to another provider.

Per workflow:
- Create an **error workflow** that starts with **Error Trigger** (`n8n-nodes-base.errorTrigger`) and
  sends Slack/email with `{{ $json.workflow.name }}`, `{{ $json.execution.url }}` and
  `{{ $json.execution.error.message }}`.
- In each production workflow: *Workflow settings → Error workflow* → select it
  (JSON: `"settings": { "errorWorkflow": "<workflow id>" }`).

Explicit failures: **Stop and Error** node when validation fails (e.g. missing email), so the run is
marked failed and the error workflow fires.

## Best practices (enterprise-scale)

- Name nodes by intent ("Get open tickets", not "HTTP Request1"). Expressions reference names.
- Use sticky notes to explain sections. Keep one responsibility per subworkflow.
- Batch large datasets with Loop Over Items and add Wait nodes to respect API rate limits.
- Make writes idempotent (upsert by key) so retries don't duplicate rows or messages.
- Keep dev and prod separate (separate instances or credentials). Version workflows by exporting JSON to git.
- Use human-in-the-loop (Slack/Gmail "send and wait for approval") before irreversible AI actions.
