# Local infrastructure

1. Copy `.env.example` to `.env` and replace both placeholders with local-only passwords.
2. Start: `docker compose -f infrastructure/compose.yaml up -d`.
3. Check: `docker compose -f infrastructure/compose.yaml ps`.
4. Stop: `docker compose -f infrastructure/compose.yaml down`.
5. Destructive reset: `docker compose -f infrastructure/compose.yaml down -v`.

Local development only. Do not expose service ports publicly or reuse these credentials elsewhere.
