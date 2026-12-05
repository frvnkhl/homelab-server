---
status: planned
created: 2026-12-04
updated: 2026-12-05
category: infrastructure
priority: high
tags:
  - homelab
  - python
  - apple-silicon
  - local-ai
  - self-hosting
  - pwa
---

# Homelab — Mac mini Home Server Manager

## Vision

Build a lightweight macOS-native management server that monitors and controls my home infrastructure through a secure, versioned API. A separate responsive web client will eventually provide a single control centre for my MacBook, iPhone and Mac mini over Tailscale.

This is primarily a hobby backend and systems-engineering project. I am an experienced React/TypeScript/React Native developer who wants to learn Python and lower-level concepts by implementing the backend myself, with AI acting as a mentor. Learn on demand; do not turn this into a prerequisite course or delivery deadline.

## Existing environment

- Mac mini M5 Pro, 48 GB unified memory, 512 GB internal SSD.
- MacBook Air M4 with Zed remote development over SSH; iPhone.
- External storage including a 1 TB NVMe and 512 GB SATA SSD; verify current mount names and paths.
- Tailscale, Jellyfin, MongoDB 8.0 and MLX already in use.
- Local Qwen model at `/Volumes/Vault/ai/models/qwen-uncensored`: reported 24.4B parameters, 4-bit quantization, vision, about 15 GB weight files.
- Qwen2.5-Coder 7B model and existing MLX tooling for coding experiments.
- PostgreSQL is planned; Immich is not yet installed. Neither is a blocker for starting development.
- Proton Drive may be an off-site backup option; investigate reliable automation before committing.

## Accepted architectural decisions

1. Separate backend and frontend repositories, not a monorepo.
2. Backend is an independent product and runs without any UI.
3. Feature-oriented modular monolith with lightweight internal layering.
4. Native macOS backend, not Dockerized; manage Docker services as appropriate.
5. Versioned REST API and OpenAPI contract; generate TypeScript types later.
6. Responsive web/PWA first; optional Capacitor wrapper in the web repo or separate RN client only when justified.
7. Private Tailscale access; no public management dashboard.
8. Backend-first development. No frontend scaffolding this weekend.
9. SQLite for internal persistence, not a dependency on managed PostgreSQL or MongoDB.
10. Just-in-time learning, manual backend implementation, AI mentorship rather than delegation.

## Repositories and planning

- `homelab-server`: create first; Python package, API, tests and native deployment.
- `homelab-web`: later, responsive React PWA.
- `homelab-mobile`: optional future RN client.
- Shared SDK: extract only if multiple clients justify it.

One GitHub Projects board across repositories. Suggested columns: Backlog, Ready, In progress, Testing, Done. Obsidian is for ideas and knowledge; repository PROJECT.md is the implementation specification; keep the vault copy aligned when decisions change. AGENTS.md establishes collaboration rules. Prefer lightweight issues and small commits over formal sprints.

## Stack

Backend: Python (3.13 suggested; verify compatibility), uv, FastAPI, Uvicorn, Pydantic, psutil, httpx when needed, standard library (pathlib, subprocess, asyncio, signal, logging, sqlite3). Add Docker SDK, psycopg and pymongo only when required. Separate MLX environments and subprocesses from the management server.

Development: Zed over SSH, Git/GitHub, Ruff, Basedpyright, pytest. Some tooling is already set up; inspect before reinstalling.

Web later: React, TypeScript, Vite, TanStack Router and Query, Tailwind, shadcn/ui, Recharts, openapi-typescript; PWA manifest and suitable caching. No SSR needed. Evaluate Capacitor only for missing native APIs; native RN remains optional.

Deployment: launchd, native macOS process, private HTTPS through Tailscale Serve. Separate repos do not require separate public origins; reverse proxy API and web under one origin where convenient. Choose deployment routing later.

## Backend architecture

Proposed target structure (create only files needed now):

```text
homelab-server/
  AGENTS.md
  PROJECT.md
  README.md
  pyproject.toml
  uv.lock
  .python-version
  src/
    homelab/
      __init__.py
      main.py
      core/
        config.py
        logging.py
        exceptions.py
      modules/
        system/
        storage/
        processes/
        network/
        services/
        databases/
        inference/
        chat/
        backups/
        auth/
  tests/
    unit/
    integration/
  deploy/
    launchd/
  docs/
```

Each module owns its data and behavior. A module may contain collector.py, schemas.py, service.py and router.py, but do not manufacture layers that merely forward calls. Service management may later need providers for Homebrew, launchd and Docker. Inference may need discovery, lifecycle and supervisor components.

A collector/provider reads the OS or external service; application logic interprets results; routers expose thin HTTP interfaces. Keep underlying functionality callable from scripts or a future CLI. Explicit module interfaces and one-way dependencies; core holds shared infrastructure, not miscellaneous logic. Avoid circular imports, premature abstractions, microservices, CQRS, event buses, Redis, Celery and unnecessary ORMs.

## Development phases

### Phase 1 — Foundation (this weekend)

- [ ] Create private backend repository and GitHub board.
- [ ] Review existing Python, uv, Zed, Ruff and Basedpyright setup.
- [ ] Initialize package and establish test workflow.
- [ ] Establish simple configuration and logging as needed.
- [ ] Record project and collaboration instructions.
- [ ] Install PostgreSQL for general development (independent of app).

### Phase 2 — System observability (this weekend)

- [ ] Static system identity: hostname, macOS version, architecture, CPU cores, uptime.
- [ ] CPU: overall/per-core utilization, sampling interval and load averages.
- [ ] Memory: total, available, usage, swap; understand compression, unified memory and macOS memory pressure.
- [ ] Storage: mounted volumes, capacity, APFS relationships and disk I/O counters.
- [ ] Process discovery: PID, owner, status, CPU and RSS; understand limitations of attributing unified/GPU memory.
- [ ] Networking: interfaces, addresses and traffic counters.
- [ ] Listening TCP ports and associated processes, with permission-aware partial results.
- [ ] Typed data structures and tests for collectors; compare results against native utilities.
- [ ] Optionally expose working collectors through a minimal local FastAPI API when ready.

Goal: a tested read-only Python backend that understands the machine. Don't require completing every item over the weekend.

### Phase 3 — Service management

- Configured service registry; discover Homebrew and launchd services.
- HTTP, TCP and application-specific readiness checks; concurrent checks with timeouts.
- Distinguish installed, configured, running and healthy states.
- Recent service logs; bounded output and secret redaction.
- Controlled start/stop/restart of allowlisted services; native providers and Docker integration.
- Test lifecycle on disposable processes before managing real databases.
- Databases: PostgreSQL/MongoDB health, connections, size and later verified backup jobs; SQLite file monitoring for explicitly configured files.

### Phase 4 — API and persistence

- Thin FastAPI routers, typed requests/responses, OpenAPI, exception handling and tests.
- SQLite for service configuration, preferences, conversations, audit and job history when needed; SQL migrations.
- Authentication and authorization before remote access; admin action logging.
- API can be introduced incrementally before this phase; this phase completes shared API concerns.

### Phase 5 — Local AI

- Discover configured model directory and parse model metadata; show quantization, memory estimates and modality.
- Manage MLX inference subprocesses, readiness, logs, error recovery and graceful termination.
- Model selection, on-demand loading, switching and idle unloading; do not unload during active generation.
- Account for memory pressure and concurrent requests; serialize conflicting lifecycle actions.
- Proxy streaming chat, support cancellation and persistent shared conversation history.
- Vision attachments for supported models, with size limits.
- Later: parameters, generation statistics, model downloads, embeddings and RAG.
- Preserve existing autocomplete access; distinguish managed inference instances and their ports.

### Phase 6 — Web client

- Responsive system dashboard, storage, processes, listening ports, service health and controls.
- Database monitoring, AI model management and chat.
- Installable PWA for iPhone and supported desktop browsers; shared server-side chat history.
- Quick links to Immich and Jellyfin.
- Generate client types from OpenAPI. Optional Capacitor or RN later; not an MVP requirement.

### Phase 7 — Deployment and expansion

- Native launchd persistence, private Tailscale HTTPS, test reconnect/restart and recovery.
- Immich installation and official iOS app photo upload; management app monitors it rather than implementing photo uploads.
- Scheduled backups, job progress/history, failure notifications, separate media/database backup and restore tests.
- Advanced monitoring: GPU, temperatures, network/disk history, occupied development ports.
- Later: controlled updates, reboot/shutdown, notifications, CLI and potential open-source distribution.

## Proposed API contract

Use /api/v1 as a prefix; exact contracts emerge from implementation.

- GET /system, /system/cpu, /system/memory
- GET /storage, /processes, /network, /network/ports
- GET /services, /services/{id}, /services/{id}/logs
- POST /services/{id}/start, /stop, /restart (under the same service ID)
- GET /databases
- GET /models, /models/status; POST /models/{id}/start or /stop
- POST /chat; GET /conversations and /conversations/{id}
- GET /backups; POST /backups/{id}/run; GET /backups/jobs/{id}

Polling for live metrics initially; HTTP streaming/SSE for chat and optionally job progress. WebSockets only if justified. API versioning and typed errors are important for independent clients.

## Infrastructure and ports

Proposed defaults, not verified assignments:

| Service | Local port |
|---|---:|
| SSH | 22 |
| PostgreSQL | 5432 |
| MongoDB | 27017 |
| Jellyfin | 8096 |
| Immich | 2283 |
| MLX | 8080 |
| Management API | 9000 |
| Web service (later) | 9001 |
| FastAPI development | 8000 |
| Vite development | 5173 |
| Other dev apps | 3000–3099 |

Inspect actual listeners with `lsof -nP -iTCP -sTCP:LISTEN`; elevated inspection may reveal additional processes. Keep databases bound to localhost; SSH forwarding for remote dev. Separate database roles per project. Install versioned PostgreSQL via Homebrew (18 suggested); inspect authentication and keep Immich's bundled PostgreSQL separate. Do not use obscure ports as a security mechanism. Plan private HTTPS endpoints only after checking existing Tailscale Serve configuration.

## Security and reliability

- No public Funnel or internet exposure of management API.
- Bind to loopback and restrict tailnet grants; authenticate and authorize clients.
- Use least privilege; never run the entire backend as root or accept arbitrary shell commands.
- Allowlist operations and resolve service/model IDs to trusted configuration, not user-supplied commands or unrestricted paths.
- Treat Docker socket access as privileged; avoid managing the very service maintaining remote connectivity without a recovery mechanism.
- Handle denied permissions, missing volumes, stale process IDs, timeouts and races gracefully.
- Design service operations to be auditable and confirm disruptive operations.
- Use secure authentication/session handling, CSRF protection if cookie-based, and avoid PWA caching of sensitive responses.
- Management app must remain functional when monitored services fail. Backups must not depend solely on the manager.
- Never store credentials in Git or Obsidian. Verify restore procedures before deleting originals.

## Learning resources (use as needed)

- Python tutorial: https://docs.python.org/3/tutorial/
- Standard library: https://docs.python.org/3/library/
- psutil: https://psutil.readthedocs.io/
- uv: https://docs.astral.sh/uv/
- Python in Zed: https://zed.dev/docs/languages/python
- FastAPI: https://fastapi.tiangolo.com/tutorial/
- Operating Systems: Three Easy Pieces: https://pages.cs.wisc.edu/~remzi/OSTEP/
- MIT Missing Semester: https://missing.csail.mit.edu/
- Tailscale Serve: https://tailscale.com/docs/features/tailscale-serve
- MLX: https://github.com/ml-explore/mlx-lm
- MLX-VLM: https://github.com/Blaizzy/mlx-vlm
- Immich: https://docs.immich.app/

Compare Python metrics with `man ps`, `man top`, `man vm_stat`, `man sysctl`, `man lsof`, `man diskutil` and `man netstat`. Study concepts only when the next task calls for them.

## Next action

Review existing development tooling, initialize the standalone backend repository and create the GitHub board. Start with one static system information collector, independent of FastAPI. Write it myself, inspect real macOS output, test it, and ask Codex for feedback. Then move to CPU sampling and memory. No frontend or comprehensive course required.

## Open questions

- Exact macOS APIs and permission requirements for memory pressure, GPU metrics and process/port inspection.
- Privileged operations and launchd user/system startup behavior.
- Best provider interfaces based on actual services.
- MLX memory admission, readiness and interoperability with existing autocomplete.
- Authentication scheme and deployment routing.
- Backup destinations, capacity and restore strategy.
- Whether PWA suffices for all clients.

All proposed stack details, names and ports can evolve; the accepted decisions and learning goal take precedence. Build for personal usefulness first, then evaluate open-source potential.
