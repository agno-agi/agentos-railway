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
   From the repository root, copy `example.env` to `.env` if `.env` is missing.

   If `http://localhost:8000/health` already answers, run `docker compose ps agentos-api`.
   Check that it publishes host port 8000 and that its source mount matches this checkout:

   ```sh
   docker inspect --format '{{range .Mounts}}{{if eq .Destination "/app"}}{{.Source}}{{end}}{{end}}' "$(docker compose ps -q agentos-api)"
   pwd -P
   ```

   Reuse the API if the paths match. If another checkout or process owns the port, tell the
   person which one and let them choose what to do before continuing.
2. **Build and configure the key.** For a fresh start, launch `docker compose build` in the
   background and keep its job handle so you can check whether it succeeds. While it runs,
   check `OPENAI_API_KEY` in `.env` without displaying it. Keep an existing key. If it is
   missing, blank, or still `sk-***`, copy the exported shell key into `.env` if available,
   without printing it.
   Otherwise open `.env` in their editor (`code .env`, `cursor .env`, or `open -t .env` on a
   Mac) and ask them to paste the key there and save. If reusing a running API, skip the
   build and do the same key check.
3. **Start.** Once the build succeeds and the key is saved, run `docker compose up -d`
   and wait for `/health`. If the build fails, read its output and fix the error before
   starting. For a running API from this checkout, run `docker compose up -d agentos-api`
   if `.env` changed, so the container picks up the key.
   If Docker reports a port or container name conflict, identify what owns it and let
   the person choose what to stop. For other startup failures, read `docker compose logs agentos-api`.
4. **A first answer.** Send a greeting to Super Agent at `/teams/superagent/runs` using
   the run command in [`AGENTS.md`](../../../AGENTS.md#develop). Check that the run succeeds
   and contains a reply. If it reports an invalid key, have the person correct `.env`,
   run `docker compose up -d agentos-api`, and retry the greeting.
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
  [Make this codebase yours](../../../README.md#make-this-codebase-yours) in the README covers the first push.
- **Coding agents.** Claude Code and Codex, each in a sandbox of its own:
  [setup-coding-agents](../setup-coding-agents/SKILL.md).
- **Production.** [deploy-platform](../deploy-platform/SKILL.md).
