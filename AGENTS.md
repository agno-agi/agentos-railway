# AgentOS: The Agent Platform for Your Company

This repository is the configuration of one AgentOS: which agents it serves, what Super
Agent can use, where it stores its data and how it is deployed. People talk to one agent,
Super Agent (`superagent`), and it runs the others. To change the platform, change this
repository, have a person review the change and deploy it.

Super Agent, Platform Builder, Mini Agent, Studio, authorization, the durable queue and
sandbox lifecycle belong to Agno. `CLAUDE.md` links to this file.

## Working rules

- Read the relevant source and `git status` before editing. Keep unrelated changes and stay
  within the requested scope.
- Do not recreate framework components or work around a framework rejection. Check behavior
  against the Agno version pinned in `pyproject.toml`.
- Keep the template lean. Add abstractions, tests and infrastructure only for a concrete need.
- Never print or commit credentials.
- `.mcp.json` connects you to the Agno documentation. Use it to check how Agno behaves
  before you change how this repository uses it.

## Skills

Read the matching skill in `.agents/skills/` before starting; `.claude/skills` links there.

| Task | Skill |
| --- | --- |
| Set the platform up locally | [setup-platform](.agents/skills/setup-platform/SKILL.md) |
| Turn on coding agents and their sandboxes | [setup-coding-agents](.agents/skills/setup-coding-agents/SKILL.md) |
| Add an agent | [create-agent](.agents/skills/create-agent/SKILL.md) |
| Make a named change to an agent, or add something Studio can use | [extend-agent](.agents/skills/extend-agent/SKILL.md) |
| Write eval cases | [create-evals](.agents/skills/create-evals/SKILL.md) |
| Find where an agent lets its users down and fix the cause | [improve](.agents/skills/improve/SKILL.md) |
| Deploy to Railway or change what is deployed | [deploy-platform](.agents/skills/deploy-platform/SKILL.md) |

## Layout

| Path | What it holds |
| --- | --- |
| `app/main.py` | The AgentOS: database, Super Agent, CompanyOS, queue and registered agents. Super Agent's own tools are listed there: web search, and `GithubTools(read_only=True)` when a GitHub token is set; keep it read-only. |
| `app/company.py` | Goal, Source and Routine declarations. |
| `app/config.yaml` | Descriptions and quick prompts shown in the UI. |
| `app/registry.py` | What Super Agent and Studio can give the agents they build: web search, GitHub reading, creating HTML, CSV, PDF and text files, shared knowledge, learning and notes. |
| `app/settings.py` | Model factories. |
| `app/interfaces.py` | MCP tools and optional Slack. Production MCP sign-in is configured in `app/main.py`. |
| `app/sandbox.py` | Sandbox switch, provider, ready repositories and checkpoints. |
| `agents/` | Agents declared in code, including the Claude and Codex coding agents. |
| `workflows/` | Workflows declared in code. `merge_ready.py` is "PR to merge-ready", registered only when both coding agents are enabled and sandboxed. Files here do not reload when saved: run `docker compose restart agentos-api`. |
| `db/` | The shared PostgreSQL database and knowledge creation. |
| `evals/` | Eval cases and the CLI entrypoint. |
| `scripts/` | Setup, validation and the AWS sandbox helper. |
| `compose.yaml`, `Dockerfile`, `railway.json`, `scripts/railway/` | Local stack, API and sandbox images, provider deployment configuration. |

## Develop

Run commands from the repository root.

```sh
cp example.env .env            # only if .env is missing; set OPENAI_API_KEY
docker compose up -d --build   # API on http://localhost:8000, no JWT in development
./scripts/setup_venv.sh && source .venv/bin/activate
./scripts/format.sh
./scripts/validate.sh          # ruff and mypy; CI runs the same script
```

Whenever `requirements.txt` changes, `deactivate` and run `./scripts/setup_venv.sh` again. A venv
behind the pinned Agno fails `validate.sh` and the evals with errors that look like bugs in this
repository.

In a sandbox, skip the `setup_venv.sh` line: the image already has every dependency, `ruff`, `pytest` and
`mypy`, and a sandbox's files count toward its memory limit. Run `format.sh` and `validate.sh` directly.

Python in `agents/`, `app/` and `db/` reloads when saved. A reload ends work in progress, so do
not save these files while a coding agent or a workflow is running. `app/config.yaml` is read when the API
loads and saving it does not reload: run `docker compose restart agentos-api`. After editing `.env`,
run `docker compose up -d agentos-api`; a restart does not read `.env` again.

To send an agent a request and read what it did:

```sh
curl -sS -X POST http://localhost:8000/agents/<agent-id>/runs \
  --form-string "message=<the request>" --form-string "user_id=<a test user>" \
  --form-string "stream=false" | jq '{status, run_id, session_id, content, tools: [.tools[]?.tool_name]}'
```

`claude-1` answers at once with `status: PENDING` and no content, and does the work in the
background. Read the result when it is done:

```sh
curl -sS "http://localhost:8000/agents/claude-1/runs/<run_id>?session_id=<session_id>" | jq '{status, content}'
```

Super Agent is `/teams/superagent/runs`; what its members did is under `.member_responses[].tools`.
Add `--form-string "session_id=<id>"` to continue a conversation. Runs are real: they spend model
calls, are saved in the database, and do what the request asks.

Dependencies are declared in `pyproject.toml`. After changing them, run
`./scripts/generate_requirements.sh` and rebuild both Dockerfile targets. Do not add `uv.lock`.

## Upgrading Agno

Update the Agno pin in `pyproject.toml`, regenerate `requirements.txt` with
`./scripts/generate_requirements.sh agno`, and run `./scripts/validate.sh` with the new version.
Start the upgraded app against a disposable database initialized by the previous version, apply
any required migrations there, and verify that the existing Goal is still readable.

## Agents and storage

- Follow the agent shape in `create-agent`. Register code agents in `app/main.py` and describe
  them in `app/config.yaml`.
- Everything shares one database: call `get_postgres_db()` with no arguments. Create a
  knowledge base with `create_knowledge()` so it gets its own contents store.
- Shared resources come from `app/registry.py`: `shared_knowledge` (operator documents),
  `shared_learning` (per-user profiles and memories) and `shared_notes.tools(name="notes")` (one notebook
  in PostgreSQL, shared by everyone, which Super Agent also writes). The company's rules belong in
  the CompanyOS wiki, in `wiki/rules.md`.
- Documents get into `shared_knowledge` through the Knowledge page in the AgentOS UI or
  `POST /knowledge/content`. Super Agent cannot add them, and says so when asked.

## CompanyOS

- `app/company.py` declares the `AgentOS maintenance` Goal (id `this-agentos`) and its
  `agentos-maintenance` Routine: Mondays at 09:00 UTC, enabled by default. It compares the Agno
  version pinned in this repository's `pyproject.toml` with the one the template pins and, when
  the template's is newer, proposes one Task, "Upgrade to Agno X". It proposes nothing else and
  accepts nothing.
- Goals with `sync_on_deploy=True` reconcile their declared name, objective, Sources and
  Routines at startup. Deploy once with the existing declarations to establish a baseline.
  Later deploys preserve conflicting edits, paused Routines, and Sources added through chat.
- Leave Routine executors unset to use Agno's default. Explicit executors must be registered
  agents, teams or workflows.
- Assign sandboxed coding Tasks explicitly to `claude-1` or `codex-1`.
- When a person sends a Task back with a change, Super Agent starts it again at once. When they
  say to hold it, it stays Ready until someone asks for it to start, or the hourly automation
  picks it up.
- Super Agent cannot run a Routine on demand. `POST /company/routines/<id>/trigger` can.

## Coding agents and sandboxes

To set them up, follow the [setup-coding-agents](.agents/skills/setup-coding-agents/SKILL.md)
skill; [docs/coding-agents.md](docs/coding-agents.md) is the reference. When changing this code:

- The coding agents `claude-1` and `codex-1` are declared in `agents/coding_agents.py`. One is on when
  its factory is in the `agents` list in `app/main.py`. Keep their IDs. Each is one worker with one
  sign-in: `CLAUDE_1_OAUTH_TOKEN` and `CODEX_1_AUTH_JSON` (or `CODEX_1_ACCESS_TOKEN`) put them on plans; with none
  set they use `ANTHROPIC_API_KEY` and `OPENAI_API_KEY`, which is a supported choice. A coding agent on
  a plan must never be given the API key. `codex-1` on a plan runs one piece of work at a time.
- A sandbox runs the Agno its image was built with. The `agno-sandbox` entry in `compose.yaml`
  rebuilds that image with the API on `docker compose up -d --build`; keep it on when sandboxes
  are on. An old image fails with errors that look like bugs in `agents/coding_agents.py`, such
  as an unexpected keyword argument.
- Without a sandbox they run in the project root on the API host. With `SANDBOX_ENABLED = True`
  in `app/sandbox.py` each conversation or Task gets a sandbox of its own. It starts empty and
  the coding agent clones what the work names with git. `REPOSITORIES` lists repositories to
  have cloned and ready; it is not a limit, and nothing has to be set. The GitHub token is the
  limit on what a coding agent can reach.
- `SANDBOX_PROVIDER` selects `docker` (local) or `agentcore` (hosted). A wrong provider or
  missing AgentCore settings must stop startup, never fall back to running on the host.
- Mount the Docker socket only for local Docker sandboxes, and only into the API container;
  sandboxes must not receive it.
- Runtime ARNs, buckets and tokens come from the environment and are never committed.
  Checkpoints go to `tmp/checkpoints` locally and S3 when hosted, not PostgreSQL.
- A Task for a coding agent needs no Goal and no Source. Its brief names the repository, and the
  branch or pull request when there is one.

## Production

The deployment target is Railway, through `railway.json`, `scripts/railway/` and the
[deploy-platform](.agents/skills/deploy-platform/SKILL.md) skill. Follow the
[production setup](README.md#deploy-in-production). Run one API instance with persistent
PostgreSQL; read [docs/scaling.md](docs/scaling.md) before adding replicas.
Keep production authorization enabled (`RUNTIME_ENV=prd`); the verification key must be
configured before the API can start. Preserve provider settings and existing database data.

Removing a declaration does not remove saved records. Before renaming or removing a
component, check saved schedules and Studio references, and keep existing sessions, notes and
Company work.

## Verification

| Check | What it shows |
| --- | --- |
| `./scripts/validate.sh` and `git diff --check` | Formatting, lint and types. |
| `./scripts/mcp_check.sh` | MCP handshake and required tools, without a model call. It checks the local stack unless `AGENTOS_URL` is exported. |
| `python -m evals --tag smoke` | The cases tagged `smoke` in `evals/cases.py`. Spends model calls, needs PostgreSQL and saves results. |

A running API does not show that agents, coding agents or CompanyOS Tasks work; run them.
Local checks do not show that a deployment works. Record what you checked in `tmp/VERIFY.md`.
Keep evals in `evals/cases.py` with Agno's `criteria` and `expected_tool_calls`; do not add
custom scoring or cleanup machinery.
