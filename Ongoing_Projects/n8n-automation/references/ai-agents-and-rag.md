# AI agents, RAG and multimodal

## AI Agent anatomy

Root node `@n8n/n8n-nodes-langchain.agent` with sub-nodes plugged in underneath:

| Slot | Required | Common sub-nodes (type) | Connection type |
|---|---|---|---|
| Chat Model | yes | `lmChatOpenAi`, `lmChatAnthropic`, `lmChatGoogleGemini`, `lmChatOllama` | `ai_languageModel` |
| Memory | no | `memoryBufferWindow` (Simple Memory), `memoryPostgresChat`, `memoryRedisChat` | `ai_memory` |
| Tools | no | `toolWorkflow`, `toolHttpRequest`, `toolCalculator`, `toolCode`, app tools like `n8n-nodes-base.gmailTool`, `n8n-nodes-base.googleSheetsTool`, `n8n-nodes-base.slackTool`, `vectorStore*` in tool mode | `ai_tool` |

(The langchain types are prefixed with `@n8n/n8n-nodes-langchain.`)

Agent parameters to set:
- **Prompt source**: with a Chat Trigger, use "Take from previous node automatically" (it
  reads `chatInput`). Otherwise use "Define below": `promptType: "define"`, `text: "={{ $json.body }}"`.
- **System message** (`options.systemMessage`): role, rules, output format, and *when to use
  each tool*. Agents pick tools based on the tool's name and description, so write
  tool descriptions as instructions (for example "Use this to send the reply email once the draft is final").
- **Memory session key**: with a Chat Trigger this is automatic (`sessionId`). For email or Slack,
  set a custom key such as the thread ID or sender so each conversation keeps its own memory.
- **Let the model fill tool params**: in tool sub-nodes, use `{{ $fromAI('to', 'recipient email', 'string') }}`
  (or the ✨ button in the editor) so the agent decides those values.

Structured output: enable "Require Specific Output Format" and attach a Structured Output
Parser (`outputParserStructured`, connection `ai_outputParser`) when downstream nodes need fields.

## Email AI agent (course demo)

`Gmail Trigger (poll every minute, unread)` → `AI Agent` (system message: triage + draft reply;
tools: Gmail tool to send/reply or create draft, optional Google Sheets tool to log) →
optional `Gmail: add label / mark read`. Memory key = `{{ $json.threadId }}`.
See `assets/ai-email-agent.json`.

Safety default: have the agent **create drafts** (or post to Slack for approval) instead of
sending automatically, until the user trusts it.

## RAG customer-support agent

Two workflows (or two branches):

**1. Ingest (run when docs change)**
`Google Drive Trigger / Manual` → `Google Drive: Download file` → `Vector Store (mode: Insert Documents)`
with sub-nodes:
- Embeddings: `embeddingsOpenAi` (e.g. `text-embedding-3-small`) → `ai_embedding`
- Document loader: `documentDefaultDataLoader` (binary mode for PDFs/Docs) → `ai_document`
- Splitter (into the loader): `textSplitterRecursiveCharacterTextSplitter` (chunk ~1000, overlap ~200) → `ai_textSplitter`

Vector stores: `vectorStoreInMemory` (demo only; lost on restart), `vectorStorePinecone`,
`vectorStoreSupabase`, `vectorStoreQdrant`, `vectorStorePGVector`.

**2. Query**
`Chat Trigger` → `AI Agent` + chat model + memory + **Vector Store in tool mode**
(`mode: retrieve-as-tool`, with a tool description such as "Search the company knowledge base for
policies, pricing and FAQs") with the *same* embeddings model and index/collection name as ingest.

System message: answer only from the retrieved context, say "I don't know" otherwise, and cite the doc.

Gotchas: the embedding model must match between ingest and query. Re-ingesting duplicates
chunks unless you clear the namespace or upsert by ID. The in-memory store is per-instance.

## Text-to-image / text-to-video

- **Image**: the OpenAI node (`@n8n/n8n-nodes-langchain.openAi`, resource *Image*, operation
  *Generate*) returns binary data. Pass it to Google Drive *Upload*, Slack *Upload file*, or Gmail
  attachment (binary property, usually `data`). Other providers work through an **HTTP Request** with an API key
  credential (Header Auth).
- **Video** (and slow image APIs) are usually async:
  `HTTP Request (create job) → Wait (e.g. 30s) → HTTP Request (get status) → IF status == done`.
  On false, loop back to the Wait node. On true, download the file (HTTP Request with
  *Response Format: File*) → Drive or Slack. Add a max-attempts counter so the loop can't spin forever.
- Chain an LLM first to turn a short idea into a detailed prompt. This gives noticeably better results.

## Multi-agent coordination

Give a "manager" agent tools that are other agents: each specialist lives in its own workflow
(Execute Workflow Trigger → AI Agent → return field) and is attached to the manager through
`toolWorkflow` ("Call n8n Workflow Tool") with a clear description. See
`subworkflows-and-errors.md`.
