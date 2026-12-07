---
name: setup-coding-agents
description: Turn on the coding agents on this AgentOS, Claude Code (claude-1) and Codex (codex-1). Sign each one in, run them in Docker sandboxes on this computer or on AWS for the deployed platform, give them GitHub access and show each one finishing real work. Use when the person wants coding agents, Claude Code or Codex on the platform, sandboxes, or coding agents that open pull requests. To set up the platform itself use setup-platform; to deploy it use deploy-platform.
---

# Set up coding agents

Your job is to get the person's coding agents working: signed in, running in a sandbox, and
reachable from AgentOS and from the person's own Claude. Do everything you can yourself and
stop only for what needs a person: a sign-in in a browser, a token, a click in a dashboard.

You are done when each coding agent you turned on has finished a small task in its sandbox
and you have read the result back. A platform that starts does not show a coding agent
works; a finished run does.

[docs/coding-agents.md](../../../docs/coding-agents.md) is the reference for everything
below. Follow it rather than guessing.

## Rules

- Never put a token on screen. Do not run `claude setup-token`, do not print `.env` or
  `auth.json`, and do not echo a setting's value. Check that a setting is set by its name
  only (step 1 shows how).
- Each coding agent gets its own sign-in. Never give one sign-in to two coding agents, and
  never use the person's own `~/.codex` sign-in: Codex replaces its tokens as it works, so
  the copy left on their laptop stops working.
- Ask before a run that pushes to GitHub, and before `scripts/aws.py apply`, which creates
  resources AWS charges for.
- The platform must be running locally first. If `http://localhost:8000/health` does not
  answer, run [setup-platform](../setup-platform/SKILL.md) first.

## 1. What is there now

Read, and tell the person in two or three lines what you found:

- The `agents` list in [`app/main.py`](../../../app/main.py): are `create_claude_agent()`
  and `create_codex_agent()` there, or commented out?
- `SANDBOX_ENABLED` and `REPOSITORIES` in [`app/sandbox.py`](../../../app/sandbox.py).
- The Docker socket line under `agentos-api.volumes` in
  [`compose.yaml`](../../../compose.yaml): on or commented out?
- Whether the sandbox image exists: `docker image inspect agno-sandbox:local`.
- Which sign-ins are set, by name only:

  ```sh
  grep -oE '^(CLAUDE_[0-9]+_OAUTH_TOKEN|CODEX_[0-9]+_(AUTH_JSON|ACCESS_TOKEN)|ANTHROPIC_API_KEY|GH_TOKEN)=.' .env | cut -d= -f1
  ```

Then ask which coding agents they want (`claude-1`, `codex-1` or both) and how each signs
in. If they have no preference, recommend both, on the plans they already pay for.

## 2. Sign them in

Each coding agent uses a plan when it has a plan sign-in, and an API key otherwise. The
table in [the coding agents guide](../../../docs/coding-agents.md#plan-sign-in) says
which one wins.

**`claude-1` on a Claude plan.** The person runs this in their own terminal, not through
you, because it prints the token:

```sh
claude setup-token
```

They approve it in the browser and get a token starting `sk-ant-oat01-`. Open `.env` in
their editor (`code .env`, `cursor .env`, or `open -t .env` on a Mac) and ask them to paste it
into `CLAUDE_1_OAUTH_TOKEN`. A terminal editor opened from your shell hangs the session.

**`codex-1` on a ChatGPT plan.** Have the person follow the
[dedicated sign-in steps](../../../docs/coding-agents.md#plan-sign-in)
in their own terminal. They create a new temporary folder, sign in, and copy the one-line
credential into `CODEX_1_AUTH_JSON` in their editor. Once they have saved it, they can
delete that temporary folder. Verify only that the setting is present.

On a ChatGPT sign-in, `codex-1` does one piece of work at a time. On ChatGPT Enterprise, a
Codex access token in `CODEX_1_ACCESS_TOKEN` has no such limit; set that or
`CODEX_1_AUTH_JSON`, never both, or AgentOS does not start.

**On an API key instead.** `claude-1` uses `ANTHROPIC_API_KEY`, which the person pastes into
`.env` in their editor. `codex-1` uses `OPENAI_API_KEY`, which is already set. Work is billed
at API prices.

## 3. Turn them on

In [`app/main.py`](../../../app/main.py), import `create_claude_agent` and
`create_codex_agent` from `agents.coding_agents` and call them in the `agents` list. If the
lines are there but commented out, uncomment them. Keep the person's other agents. For a
second coding agent of the same kind, add `create_claude_agent(2)` with its own
`CLAUDE_2_OAUTH_TOKEN`.

## 4. Give them a sandbox

A sandbox gives each conversation and each Task its own container, so a coding agent cannot
touch this computer's files. Recommend it. Without one, coding agents run inside the API
container on this repository's files; that is only for one trusted person, and they must
choose it knowingly.

1. In [`app/sandbox.py`](../../../app/sandbox.py), set `SANDBOX_ENABLED = True`.
2. In [`compose.yaml`](../../../compose.yaml), uncomment the
   `/var/run/docker.sock:/var/run/docker.sock` line. The API uses it to start sandboxes; the
   sandboxes themselves never get it.
3. In the same file, uncomment the `agno-sandbox` entry. It builds the image sandboxes start
   from, `agno-sandbox:local`, and starts no service.
4. Start the platform again: `docker compose up -d --build`, then wait for `/health`. It
   builds the API and the sandbox image; the first build takes several minutes.

A sandbox starts empty, and the coding agent clones what the work names. `REPOSITORIES` lists
repositories to have cloned and ready in every sandbox. Suggest the person's main repository,
or leave it empty. It does not limit what a coding agent can clone; the GitHub token does.

`docker compose up -d --build` rebuilds the sandbox image with the API, so both hold the same
Agno after an upgrade or a Dockerfile change.

## 5. GitHub access

Without a token, coding agents can clone public repositories but cannot push. To work on
private repositories and open pull requests, the person creates a fine-grained token limited
to the repositories they mean, as in
[Publish changes to GitHub](../../../docs/coding-agents.md#publish-changes-to-github), and
pastes it into `GH_TOKEN` in their editor. Every coding agent run pushes as that token, so
the repositories it can reach are the limit on what coding agents can change.

After any change to `.env`, run `docker compose up -d agentos-api`; a restart does not read
the file again.

## 6. Show each one working

Send each coding agent you turned on this request, with the command in
[`AGENTS.md`](../../../AGENTS.md#develop) (`/agents/claude-1/runs`, then
`/agents/codex-1/runs`):

> Create sandbox-check.txt containing "The sandbox is working", then read it back. Do not
> commit or push anything.

The first run starts a sandbox and takes a minute or more. `codex-1` waits and answers with
`status: COMPLETED`. `claude-1` answers at once with `status: PENDING` and no content: read
its result with the second command in the same section of `AGENTS.md`, and ask again until
it is `COMPLETED`. Either way, check that the answer reads the file back. If it fails:

- A sign-in error means the setting in `.env` is wrong, expired or empty. A coding agent with
  a plan sign-in never falls back to the API key; make a new sign-in the same way.
- An "unexpected keyword argument" error means the sandbox image is older than the API
  image: the `agno-sandbox` entry in `compose.yaml` is off. Do steps 4.3 and 4.4.
- Another error about the image means step 4.4 did not finish. One about the Docker socket
  means the line in `compose.yaml` is still commented out.
- For anything else, read `docker compose logs agentos-api`.

With `GH_TOKEN` set, offer one real task on a repository the person names, and ask first,
because it pushes a branch:

> In YOUR-ORG/YOUR-REPO, make one small improvement on a new branch, run the checks and open
> a draft pull request. Do not merge it.

## 7. From the person's own Claude

The coding agents are now reachable over MCP, so the person can hand work to them from the
Claude or ChatGPT they already use. Local Compose runs MCP in development mode without sign-in. One command adds the platform to the coding clients on this computer (Claude Code,
Claude Desktop, Codex, Cursor):

```sh
uvx agno connect --url http://localhost:8000
```

Then, in a new Claude Code session: "Ask claude-1 on AgentOS to review the open pull
requests in YOUR-ORG/YOUR-REPO." For the deployed platform, use the same command with
`--url <AGENTOS_URL>` and sign in with Agno.

Tell the person there are two ways to hand work over, one for a quick task and one for a long
one. They are in
[Hand off work from an MCP client](../../../docs/coding-agents.md#hand-off-work-from-an-mcp-client).

## On the deployed platform

On a deployed platform, sandboxes run on AWS AgentCore instead of Docker, and checkpoints are
kept in S3.
Do this once the platform is deployed with [deploy-platform](../deploy-platform/SKILL.md).
Follow [the AgentCore guide](../../../docs/agentcore.md) in
order:

1. **AWS profile.** Activate `.venv` (`./scripts/setup_venv.sh` if it is missing). Add
   `AWS_PROFILE` and `AWS_REGION` to `.env`. For SSO the person runs
   `aws sso login --profile <profile>` in their own terminal.
2. **Plan.** Run `scripts/aws.py plan` and show the person the account, region and resource
   names. Nothing changes.
3. **Apply.** Ask first: it creates billable resources. Then `scripts/aws.py apply` and wait
   for "Sandbox resources are ready". `scripts/aws.py status` prints the settings again later.
4. **The API's own key.** The person creates an access key for the printed `ApplicationUser`
   in the AWS console. It never passes through you.
5. **Host settings first, code second.** The person sets the connection settings printed by `scripts/aws.py status`,
   plus each coding agent's sign-in and `GH_TOKEN`, in the host's environment settings. Only
   then push the `app/main.py` and `app/sandbox.py` changes: with sandboxes on and no AWS
   settings, the API does not start.
6. **Check.** Once deployed, send each coding agent the request in step 6 from the AgentOS UI,
   in a new conversation. A healthy API alone does not show that sandboxes work.
