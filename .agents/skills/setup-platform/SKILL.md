---
name: setup-platform
description: Take this AgentOS from a fresh clone to a platform running locally, with Super Agent answering and the AgentOS UI connected. Use when the person wants to set up, install, start or get started with the platform, or bring this repository up on a new machine. To put it in production use deploy-platform.
---

# Set up the platform

Your job is to take the person from a fresh clone to a running platform and a first
conversation with Super Agent. Do everything you can yourself and stop only for what needs a
person: a key, an install or a sign-in.

You are done when Super Agent has answered a message you sent and the person has what they
need to connect the AgentOS UI. A page that loads does not show the model key works; an
answer does.

1. **Docker.** `docker info` must succeed. Start Docker if it is installed; give install
   steps if it is not.
2. **The key.** If `.env` is missing, `cp example.env .env`; the copy holds a placeholder,
   `sk-***`. It needs a real `OPENAI_API_KEY`, and the key must never appear on screen. If it
   is exported in the person's shell, write it into `.env` from there without printing it.
   Otherwise open `.env` in their editor (`code .env`, `cursor .env`, or `open -t .env` on a
   Mac) and ask them to paste it. A terminal editor opened from your shell hangs the session.
3. **Start.** If `http://localhost:8000/health` already answers, check which checkout is serving it.
   From the repository root, run `docker compose ps agentos-api`. Check that it publishes
   host port 8000, then inspect its source mount:

   ```sh
   docker inspect --format '{{range .Mounts}}{{if eq .Destination "/app"}}{{.Source}}{{end}}{{end}}' "$(docker compose ps -q agentos-api)"
   pwd -P
   ```

   Reuse the running API if both paths identify this checkout. If another checkout or process
   owns the port, tell the person which one and let them choose before sending a request.
   If the port is free, run `docker compose up -d --build`, then wait for `/health`. The first build takes a
   few minutes. If Docker says port 8000 or 5432 is taken, or that
   the name `agentos-api` or `agentos-db` is in use, something else on this computer holds
   it, often another checkout of this template. Find out what and let the person choose what
   to stop. For anything else, read `docker compose logs agentos-api`.
4. **A first answer.** Send Super Agent (`/teams/superagent/runs`) a greeting with the
   command in [`AGENTS.md`](../../../AGENTS.md#develop). A `status` of `ERROR` with a message
   about the API key means the key in `.env` is wrong. After a change to `.env`, run
   `docker compose up -d agentos-api`; a restart does not read the file again.
5. **The UI.** Give the person this, and do not wait for them to finish:

   | Setting | Value |
   | --- | --- |
   | AgentOS UI | https://os.agno.com/?ref=railway-template |
   | Connection type | **Local** |
   | Endpoint | `http://localhost:8000` |
   | Name | `Local AgentOS` |

   They sign in and choose **Connect OS**, then open Super Agent and tell it what they are
   working on.

## After it is running

Offer these. If the person has already asked for one, go on to it.

- **A first agent.** Super Agent builds one from a single request, such as "Build an agent
  that turns meeting notes into decisions and action items." Have the person type it in the
  UI: an agent belongs to the user who asked for it, and one you built over the API under a
  test user would not be theirs to change. It is saved in this platform's database. For one
  kept as a file in this repository, use [create-agent](../create-agent/SKILL.md).
- **Their own repository.** `origin` still points at the public template.
  [Make this codebase yours](../../../README.md#make-this-codebase-yours) in the README has
  the three commands.
- **Coding agents.** Claude Code and Codex, each in a sandbox of its own:
  [setup-coding-agents](../setup-coding-agents/SKILL.md).
- **Production.** [deploy-platform](../deploy-platform/SKILL.md).
