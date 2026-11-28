---
name: n8n-automation
description: Design, build, debug and deploy n8n workflow automations, from simple triggers to AI agents, RAG chatbots, multi-workflow orchestration and self-hosted n8n on Docker/AWS EC2. Produces importable n8n workflow JSON plus step-by-step setup (credentials for Google, Slack, OpenAI/Anthropic, webhooks). Use this skill whenever the user mentions n8n, wants to automate something across apps (Gmail, Google Sheets/Drive/Docs, Slack, webhooks, APIs), asks for a "workflow", "automation", "zap-like" flow, AI agent with tools/memory, email or Slack bot, RAG/vector-store chatbot, text-to-image/video pipeline, or asks how to self-host or troubleshoot n8n, even if they don't say "n8n" but describe a no-code/low-code automation they want to run.
---

# n8n Automation: Zero to Hero

This skill packages the material of freeCodeCamp's *n8n Tutorial – Zero to Hero Course*
(about 3.5 hours): fundamentals, AI agent workflows, app credentials, RAG, multimodal generation,
self-hosting and subworkflows. It is organized as a practical playbook so you can build what
the user needs rather than lecture them.

## How to work a request

1. **Pin down the automation in one sentence**: *When X happens, do Y, then Z.* X is the
   trigger and Y and Z are actions. If the trigger or the destination is unclear, ask. Everything else
   can take a sensible default.
2. **Pick the environment**: n8n Cloud or self-hosted. It changes webhook URLs, OAuth
   redirect URLs and which env vars matter. If self-hosting comes up, read
   `references/self-hosting.md`.
3. **Sketch the node chain** in plain text before writing JSON, like this:
   `Gmail Trigger → AI Agent (+ OpenAI model, memory, Gmail tool) → Slack`.
   Show the user this sketch because it's the quickest thing for them to correct.
4. **Write the workflow JSON** (format below), save it as `<slug>.json`, and run
   `python scripts/validate_workflow.py <file>` to catch broken connections, duplicate
   names, missing triggers and AI agents without a model.
5. **Give the setup checklist**: import steps, each credential to create (see
   `references/credentials.md`), what to fill in that you couldn't (IDs, channels, sheet
   URLs), and how to test (manual "Test workflow" or the test webhook URL), then how to activate.

Keep explanations short and concrete. Users of this skill range from beginners to
developers, so define jargon the first time (e.g. "an *item* is one row of data flowing
between nodes").

## Core mental model (course foundations)

- **Workflow** = nodes + connections. Execution starts at a **trigger node**.
- **Data is a list of items.** Each item is `{ "json": {...}, "binary": {...} }`. Most nodes run
  once *per item*, so a node receiving 10 items does its action 10 times. This explains
  most beginner surprises, such as duplicate emails or "why did it run 50 times?".
- **Node kinds**: *Triggers* (start), *Actions* (app integrations), *Core/logic* (IF, Switch,
  Merge, Code, Set), *Cluster nodes* (AI root nodes like AI Agent plus their sub-nodes: model,
  memory, tools, vector store).
- **Pinning data** on a node freezes its output so you can build downstream nodes without
  re-triggering. Recommend it while developing against real email, webhooks or APIs.
- **Test vs production**: a Webhook node has a *test URL* (only live while you're listening in
  the editor) and a *production URL* (only live when the workflow is **active**). Mixing them
  up is the most common "my webhook doesn't fire" cause.

For expressions, the Code node and the key node list, read `references/nodes-and-expressions.md`.

## Workflow JSON format (importable)

Users import by pasting JSON into the canvas (Ctrl/Cmd+V) or via *Workflow menu → Import from File*.

```json
{
  "name": "Example",
  "nodes": [
    {
      "parameters": {},
      "id": "a1b2c3d4-0000-4000-8000-000000000001",
      "name": "When clicking 'Test workflow'",
      "type": "n8n-nodes-base.manualTrigger",
      "typeVersion": 1,
      "position": [0, 0]
    },
    {
      "parameters": {
        "assignments": { "assignments": [
          { "id": "f1", "name": "greeting", "value": "={{ 'Hello ' + $now.toFormat('yyyy-MM-dd') }}", "type": "string" }
        ]},
        "options": {}
      },
      "id": "a1b2c3d4-0000-4000-8000-000000000002",
      "name": "Edit Fields",
      "type": "n8n-nodes-base.set",
      "typeVersion": 3.4,
      "position": [220, 0]
    }
  ],
  "connections": {
    "When clicking 'Test workflow'": {
      "main": [[{ "node": "Edit Fields", "type": "main", "index": 0 }]]
    }
  },
  "settings": { "executionOrder": "v1" }
}
```

Rules that matter:
- **Connections are keyed by node *name***, not id. Renaming a node means updating every
  connection that mentions it.
- `main` is an array of *outputs*, and each output is an array of targets. IF has two outputs
  (`[[true targets], [false targets]]`) and Switch has one per rule.
- **AI sub-nodes connect *into* the root node** with typed connections, keyed by the
  sub-node's name: `ai_languageModel`, `ai_memory`, `ai_tool`, `ai_embedding`, `ai_document`,
  `ai_textSplitter`, `ai_vectorStore`. Example:
  `"OpenAI Chat Model": {"ai_languageModel": [[{"node": "AI Agent", "type": "ai_languageModel", "index": 0}]]}`
- Values starting with `=` are expressions: `"={{ $json.email }}"`.
- Leave `credentials` out (or use placeholder names) and tell the user to select their own
  credential on each node after import. Never put real API keys in the JSON.
- `typeVersion` differs by n8n release. If a node shows "?" or an "install this node" message after import,
  tell the user to re-add that node from the panel. Don't spend effort guessing versions.

A complete working AI email agent example is in `assets/ai-email-agent.json`. Copy its
structure for agent workflows.

## Recipes from the course

| Goal | Node chain | Reference |
|---|---|---|
| Chatbot / first AI agent | Chat Trigger → AI Agent (+ Chat Model, Simple Memory) | `references/ai-agents-and-rag.md` |
| Email AI agent | Gmail Trigger → AI Agent (+ model, Gmail tool) → Gmail reply / label | `assets/ai-email-agent.json` |
| Slack bot / notifications | Slack Trigger or Webhook → logic/AI → Slack "Send message" | `references/credentials.md` |
| Google Sheets/Docs/Drive automation | Trigger → Google Sheets "Append/Get rows", Drive "Upload", Docs "Update" | `references/credentials.md` |
| Customer-support RAG agent | Ingest: Drive → Vector Store (insert) + Embeddings + Loader + Splitter; Query: Chat Trigger → AI Agent + Vector Store tool | `references/ai-agents-and-rag.md` |
| Text-to-image / text-to-video | Trigger → OpenAI "Generate image" or HTTP Request to provider → (Wait + poll loop for video) → Drive/Slack | `references/ai-agents-and-rag.md` |
| Multi-agent / modular flows | Parent → Execute Workflow (or agent "Call n8n Workflow" tool) → child with "When Executed by Another Workflow" trigger | `references/subworkflows-and-errors.md` |
| Reliability | Retry On Fail, On Error → error output, Error Trigger workflow | `references/subworkflows-and-errors.md` |
| Self-host | Docker / docker compose on AWS EC2 + reverse proxy with HTTPS | `references/self-hosting.md` |

## Debugging checklist

When a workflow misbehaves, go through these in order and say which one you think it is:
1. **Executions tab**: open the failed run and find the red node and its input data.
2. **Item count**: is a node getting more or fewer items than expected? Use Aggregate, Split Out,
   Limit, or "Execute Once" in node settings.
3. **Expression paths**: `$json` is the *current node's input*. To reach an earlier node, use
   `$('Node Name').item.json.field`. A wrong case or a missing nesting level gives an empty value.
4. **Credentials**: expired OAuth, a missing scope (Slack `chat:write`), a Google API that
   isn't enabled in Cloud Console, or a Slack bot that hasn't been invited to the channel.
5. **Test vs production URL / workflow not active.**
6. **Self-hosted**: is `WEBHOOK_URL` set to the public HTTPS URL? Is the timezone right
   (`GENERIC_TIMEZONE`)?
