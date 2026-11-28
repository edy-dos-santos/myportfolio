# Self-hosting n8n (Docker, AWS EC2)

## Quick local run (Docker)

```bash
docker volume create n8n_data
docker run -it --rm --name n8n -p 5678:5678 \
  -e GENERIC_TIMEZONE="Europe/London" -e TZ="Europe/London" \
  -v n8n_data:/home/node/.n8n \
  docker.n8n.io/n8nio/n8n
```
Open http://localhost:5678 and create the owner account. The volume keeps workflows,
credentials and the encryption key. Without it, everything is lost when the container stops.

## Production-ish: AWS EC2 + Docker Compose + HTTPS

1. **Launch EC2**: Ubuntu LTS, t3.small or larger (t2/t3.micro works for light use), 20 GB+ disk.
   Security group inbound: 22 (your IP only), 80, 443. Don't expose 5678 publicly.
2. **Elastic IP**, then a DNS **A record** `n8n.example.com → Elastic IP`.
3. **Install Docker**:
   ```bash
   sudo apt-get update && sudo apt-get install -y docker.io docker-compose-v2
   sudo usermod -aG docker $USER && newgrp docker
   ```
4. **`docker-compose.yml`** (Caddy gives automatic Let's Encrypt HTTPS):
   ```yaml
   services:
     n8n:
       image: docker.n8n.io/n8nio/n8n
       restart: unless-stopped
       environment:
         - N8N_HOST=n8n.example.com
         - N8N_PROTOCOL=https
         - N8N_PORT=5678
         - WEBHOOK_URL=https://n8n.example.com/
         - GENERIC_TIMEZONE=Europe/London
         - N8N_ENCRYPTION_KEY=${N8N_ENCRYPTION_KEY}
         - N8N_RUNNERS_ENABLED=true
       volumes:
         - n8n_data:/home/node/.n8n
     caddy:
       image: caddy:2
       restart: unless-stopped
       ports: ["80:80", "443:443"]
       volumes:
         - ./Caddyfile:/etc/caddy/Caddyfile
         - caddy_data:/data
   volumes:
     n8n_data:
     caddy_data:
   ```
   `Caddyfile`:
   ```
   n8n.example.com {
       reverse_proxy n8n:5678
   }
   ```
   `.env`: `N8N_ENCRYPTION_KEY=$(openssl rand -hex 32)`. Back this up, because credentials can't
   be decrypted without it.
5. `docker compose up -d`, then open https://n8n.example.com.

## Env vars that matter

| Var | Why |
|---|---|
| `WEBHOOK_URL` | Public base URL used in webhook and OAuth redirect URLs. If it's wrong, webhooks and Google/Slack OAuth break |
| `N8N_HOST`, `N8N_PROTOCOL` | Editor URL generation |
| `N8N_ENCRYPTION_KEY` | Encrypts stored credentials. Must stay stable |
| `GENERIC_TIMEZONE` | Schedule Trigger timezone |
| `N8N_SECURE_COOKIE=false` | Only for plain-HTTP testing on a non-localhost IP (avoid in prod) |
| `DB_TYPE=postgresdb` + `DB_POSTGRESDB_*` | Use Postgres instead of SQLite for heavier use |
| `EXECUTIONS_DATA_PRUNE=true`, `EXECUTIONS_DATA_MAX_AGE=168` | Keep the DB small |
| `EXECUTIONS_MODE=queue` + Redis + workers | Scaling out (enterprise-scale setups) |

## Operations

- **Update**: `docker compose pull && docker compose up -d`. Read the release notes for breaking changes.
- **Backup**: the `n8n_data` volume (or Postgres dump) plus the encryption key. Export workflows
  with `docker compose exec n8n n8n export:workflow --all --output=/home/node/.n8n/backup.json`.
- **Cloud vs self-host**: Cloud means no ops and managed OAuth apps. Self-host means data control, no
  execution caps, community nodes and lower cost at volume, but you own security, updates and uptime.
