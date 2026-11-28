# Credential setup

In n8n: **Credentials → Create credential** (or from any node's credential dropdown). n8n shows
the **OAuth Redirect URL** on the credential screen. Copy it exactly, because it differs between
Cloud and self-hosted (`https://<your-host>/rest/oauth2-credential/callback`).

On **n8n Cloud**, Google and Slack often have a one-click "Sign in with…" managed app. Use
it unless the user needs their own app. Self-hosted always needs the steps below.

## Google (Gmail, Sheets, Drive, Docs) via Google Cloud Console

1. console.cloud.google.com → create or select a **project**.
2. **APIs & Services → Library**: enable each API you'll use: Gmail API, Google Sheets API,
   Google Drive API, Google Docs API. (A missing API causes a "has not been used in project" error.)
3. **OAuth consent screen** (Google Auth Platform → Branding/Audience): User type **External**
   (or Internal for Workspace orgs), app name, support email. While the app is in *Testing*,
   add your Google account under **Test users**. Without this, sign-in is blocked.
4. **Credentials → Create credentials → OAuth client ID** → Application type **Web application**
   → *Authorized redirect URIs* = the redirect URL copied from n8n.
5. Paste the **Client ID** and **Client Secret** into the n8n credential (Gmail OAuth2 / Google Sheets OAuth2 / …)
   → **Sign in with Google** → grant access.
6. Self-hosted needs HTTPS and a real domain for Google to accept the redirect (localhost works for
   local testing). Testing-mode refresh tokens expire after about 7 days, so publish the app for long-running use.

## Slack

1. api.slack.com/apps → **Create New App** → From scratch → pick workspace.
2. **OAuth & Permissions → Bot Token Scopes**: typically `chat:write`, `channels:read`,
   `channels:history`, `groups:read`, `im:history`, `users:read`, `files:write` (for uploads),
   `reactions:write` as needed.
3. **Install to Workspace** → copy the **Bot User OAuth Token** (`xoxb-…`) into an n8n
   *Slack API* credential (Access Token). Alternatively use Slack OAuth2 with Client ID/Secret and the redirect URL.
4. In Slack, **invite the bot to the channel** (`/invite @YourBot`), otherwise you get `not_in_channel`.
5. For the **Slack Trigger**: under **Event Subscriptions** enable events, set the Request URL to the
   trigger's webhook URL (it must be public HTTPS, so use the production URL and an active workflow), and
   subscribe to bot events like `message.channels` or `app_mention`. Add a **Signing Secret** to the credential.
6. Guard against loops: filter out messages from the bot itself (`bot_id` present) before replying.

## LLM providers

- OpenAI: platform.openai.com → API keys → *OpenAI* credential. Needs billing credit.
- Anthropic: console.anthropic.com → API keys → *Anthropic* credential.
- Google Gemini: aistudio.google.com → API key → *Google Gemini(PaLM) API* credential.
- Any other REST API: **Header Auth** credential (e.g. name `Authorization`, value `Bearer <key>`)
  used by the HTTP Request node. The course's lab environment provided an API key the same way.

## Security habits

- Never paste keys into node fields or expressions. Always use credentials, which are encrypted with
  `N8N_ENCRYPTION_KEY` on self-hosted.
- Exported workflow JSON contains credential *names/IDs* but not secrets, so it's safe to share.
- Use least-privilege scopes, and a separate Google project or Slack app per environment.
