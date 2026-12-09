# Run coding agents on AgentOS

You can give Claude Code (`claude-1`) or Codex (`codex-1`) a repository and ask it to review a change, run tests, or open a pull request. To have your own coding agent handle setup, ask it to run `/setup-coding-agents`.

## Run your first task

The starter ships with both agents disabled. If you enable one without a sandbox, its commands run in the API container with access to the host's files and environment. Use Docker for a local sandbox. For production, follow the [AgentCore setup](agentcore.md) before enabling an agent.

1. Start with the [local platform setup](../README.md#or-run-it-yourself). Codex can use the existing `OPENAI_API_KEY`. For Claude, add `ANTHROPIC_API_KEY` to `.env`. To use a subscription, follow [Plan sign-in](#plan-sign-in).
2. In [app/main.py](../app/main.py), uncomment the import and matching factory call for each agent you want. In [app/sandbox.py](../app/sandbox.py), set `SANDBOX_ENABLED = True`.
3. In [compose.yaml](../compose.yaml), uncomment the Docker socket mount under `agentos-api` and the entire `agno-sandbox` service. From the repository root, run `docker compose up -d --build`. Compose builds the sandbox image and gives the local API access to the Docker daemon.
4. In the AgentOS UI, open each enabled agent and ask it to run this task:

   > Create a file named sandbox-check.txt containing a random word. Read the file back and tell me the word.

   In the same conversation, ask it to read the file again. Both runs should finish and return the same word. Local sandbox checkpoints live in `tmp/checkpoints`.

For your first repository task, try “Review the latest commit in YOUR-ORG/YOUR-REPO and explain what changed.” The agent can clone a public repository by URL. If you work on the same repositories often, add them to `REPOSITORIES` in [app/sandbox.py](../app/sandbox.py) to have them ready in each new sandbox.

## Plan sign-in

Use a dedicated sign-in for each coding agent. A configured plan credential takes precedence over its API key. If that credential expires, renew it. For local development, save credentials in `.env`. For a deployed API, use your host’s secret settings.

| Agent | How to sign in |
| --- | --- |
| Claude Code | Run `claude setup-token` in your own terminal, complete browser sign-in, and save the token as `CLAUDE_1_OAUTH_TOKEN`. |
| Codex with ChatGPT | Create a dedicated login using the commands below and save its JSON as `CODEX_1_AUTH_JSON`. This sign-in handles one run at a time. |
| Codex with a ChatGPT Enterprise access token | If your workspace issues Codex access tokens, set `CODEX_1_ACCESS_TOKEN` and leave `CODEX_1_AUTH_JSON` unset. |

For the ChatGPT login, run these commands on a computer with the Codex CLI and a browser. A separate directory keeps the agent's rotating credentials apart from your personal login.

```sh
codex_login_dir=$(mktemp -d) &&
  CODEX_HOME="$codex_login_dir" codex login -c 'cli_auth_credentials_store="file"'
```

After signing in, copy the JSON from `$codex_login_dir/auth.json` into the `CODEX_1_AUTH_JSON` secret. On macOS, you can use `jq` to copy it as a single line:

```sh
jq -c . "$codex_login_dir/auth.json" | pbcopy
```

In a local `.env`, wrap the JSON in single quotes. Once you've saved it, delete the temporary login directory. AgentOS keeps the refreshed credential encrypted in PostgreSQL. After changing `.env`, run `docker compose up -d agentos-api` to load it.

## Publish changes to GitHub

Create a [fine-grained GitHub token](https://github.com/settings/personal-access-tokens/new) for the repositories the agent should work on. Grant **Contents** read access to clone private repositories. To push branches and open PRs, grant **Contents** and **Pull requests** read and write access. Editing GitHub Actions workflows also needs **Workflows** write access.

Set `GH_TOKEN` in the API’s environment. Recreate the local Compose service or redeploy the hosted API to load it. The template forwards it to sandboxes and configures Git to use it. Try “In YOUR-ORG/YOUR-REPO, fix the broken link on the pricing page and open a draft PR.”

## Hand off work from an MCP client

To connect a coding client to a local API, run `uvx agno connect --url http://localhost:8000`. For a hosted API, use its public HTTPS URL and sign in when prompted.

Ask the agent directly for a quick task. For longer work, tell Super Agent, “Hand this to Codex in the background. I'll check back here.” Return to **the same conversation** for the result. You can also look up the saved run in Sessions. If an MCP client disconnects from a direct run, use `get_sessions` and `get_session_runs` to find it.

The template gives each sandbox turn up to three hours. Work submitted through the durable queue has a separate one-hour execution limit by default, including background runs. A later sandbox turn can recover the last saved checkpoint.
