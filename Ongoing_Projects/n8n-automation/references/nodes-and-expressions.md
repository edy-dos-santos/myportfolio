# Nodes, data and expressions

## Expressions

Written inside `{{ }}` in any field (JSON value prefixed with `=`). They're JavaScript, with
Luxon for dates.

| Need | Expression |
|---|---|
| Field of current item | `{{ $json.email }}` / `{{ $json["first name"] }}` |
| Field from an earlier node (paired item) | `{{ $('Gmail Trigger').item.json.subject }}` |
| First item of an earlier node | `{{ $('Get rows').first().json.id }}` |
| All items of an earlier node | `{{ $('Get rows').all().map(i => i.json.name).join(', ') }}` |
| Now / formatting | `{{ $now.toFormat('yyyy-MM-dd HH:mm') }}`, `{{ $today.minus({days: 7}).toISO() }}` |
| Env var (self-hosted) | `{{ $env.MY_VAR }}` |
| Execution / workflow info | `{{ $execution.id }}`, `{{ $workflow.name }}` |
| Fallback value | `{{ $json.name ?? 'there' }}` |
| Inline JSON body | `={{ JSON.stringify({ text: $json.msg }) }}` |

Tip: in the editor, drag a field from the input panel into a parameter to get the correct path.

## Code node

Language: JavaScript (default) or Python. Two modes:

```js
// Run Once for All Items: must return an array of items
return $input.all().map(item => ({
  json: { ...item.json, domain: item.json.email.split('@')[1] }
}));
```

```js
// Run Once for Each Item: return one item
const j = $input.item.json;
return { json: { total: j.price * j.qty } };
```

Prefer built-in nodes (Edit Fields, Filter, Aggregate, Split Out) when they can do the job,
because they're easier for non-coders to maintain. Use Code for real transformations.

## Key nodes (type names for JSON)

**Triggers**
- Manual: `n8n-nodes-base.manualTrigger`
- Schedule: `n8n-nodes-base.scheduleTrigger`
- Webhook: `n8n-nodes-base.webhook` (set `path`, `httpMethod`; pair with `n8n-nodes-base.respondToWebhook` if `responseMode: responseNode`)
- Form: `n8n-nodes-base.formTrigger`
- Chat: `@n8n/n8n-nodes-langchain.chatTrigger`
- Gmail: `n8n-nodes-base.gmailTrigger` (polling)
- Slack: `n8n-nodes-base.slackTrigger`
- Google Drive / Sheets triggers: `n8n-nodes-base.googleDriveTrigger`, `n8n-nodes-base.googleSheetsTrigger`
- Subworkflow: `n8n-nodes-base.executeWorkflowTrigger`
- Error: `n8n-nodes-base.errorTrigger`

**Logic & data**
- Edit Fields (Set): `n8n-nodes-base.set`
- IF: `n8n-nodes-base.if` (outputs: true, false); Switch: `n8n-nodes-base.switch`; Filter: `n8n-nodes-base.filter`
- Merge: `n8n-nodes-base.merge` (append, combine by field, by position)
- Loop Over Items: `n8n-nodes-base.splitInBatches` (output 0 = done, output 1 = loop)
- Split Out: `n8n-nodes-base.splitOut`; Aggregate: `n8n-nodes-base.aggregate`; Limit: `n8n-nodes-base.limit`
- Wait: `n8n-nodes-base.wait`; Code: `n8n-nodes-base.code`
- HTTP Request: `n8n-nodes-base.httpRequest` (any REST API; supports predefined credential types and "Import cURL")
- Execute Workflow: `n8n-nodes-base.executeWorkflow`; Stop and Error: `n8n-nodes-base.stopAndError`

**Apps** (from the course): `n8n-nodes-base.gmail`, `n8n-nodes-base.googleSheets`,
`n8n-nodes-base.googleDrive`, `n8n-nodes-base.googleDocs`, `n8n-nodes-base.slack`.
Many of these also have a `...Tool` variant (e.g. `n8n-nodes-base.gmailTool`) for use as an AI agent tool.

## Node settings worth knowing

Set these in the node's Settings tab. In JSON they sit at the node level, next to `parameters`:
- `alwaysOutputData: true`: emit an empty item even when there are no results, so the flow continues.
- `executeOnce: true`: run once using only the first item.
- `retryOnFail: true`, `maxTries: 3`, `waitBetweenTries: 2000`
- `onError`: `"stopWorkflow"` (default), `"continueRegularOutput"`, `"continueErrorOutput"` (adds a second, error output)
- `notes` + `notesInFlow: true`: document intent on the canvas.
