---
name: deploy-platform
description: Deploy this AgentOS to Railway, configure the public URL for scheduling and MCP sign-in, and check the live platform. Use when the person wants the platform live or in production, wants to redeploy or update what is deployed, or wants a production setting or credential changed.
---

# Deploy the platform on Railway

Follow the [production setup](../../../README.md#deploy-in-production) for Railway. Use `./scripts/railway/up.sh --workspace YOUR_WORKSPACE` for a first deployment, `./scripts/railway/redeploy.sh` for code changes and `./scripts/railway/env-sync.sh` for settings.

Never print credentials. The JWT verification key is
public and may be shared to complete configuration.

You are done when the deployed platform runs with `RUNTIME_ENV=prd`, `/health` answers,
`/agents` refuses a request with no token, and the AgentOS UI connects and gets an answer
from Super Agent. Say which of these you checked yourself and which the person told you.

## 1. Prepare

Use the GitHub `OWNER/REPO` the person specified. If it’s unclear, ask “Which GitHub
`OWNER/REPO` should I use?” Wait for their answer before creating the repository or pushing.

Use a private repository unless they want it public. If `origin` points to the template, rename it to `upstream` and set
`origin` to their repository.

For the first push, confirm `git ls-remote origin` succeeds and returns no refs. Review
`git status` and commit the files the person wants to deploy. Keep `.env` and credentials
out of Git. Follow [Make this codebase yours](../../../README.md#make-this-codebase-yours)
to keep the original branch locally and create a fresh `main` with the same files.
Skip the branch rename if there is no local `main`. On a retry, reuse the initial
commit you already prepared. Verify `git rev-list --count main` returns `1`, then
run `git push -u origin main`.

If the remote already has commits, use its existing deployment branch and history.
Never force-push during deployment.

- Check the required tools and the authenticated provider account. Interactive
  logins belong in the user's terminal.
- Confirm the intended workspace, account, project, region, or cluster context
  before making changes. Use the inputs required by this repository's commands.
- Set up the project environment if the deploy scripts need it. Use the production
  env file documented in the README; create it from `example.env` only if absent.
  Configure credentials without printing them. Check how the deploy scripts load
  settings rather than assuming they read `.env` or exported shell variables.
- Keep production authentication enabled. Do not upload `RUNTIME_ENV=dev`.
  Configure `JWT_VERIFICATION_KEY` or a `JWT_JWKS_FILE` available on the server.
- If a sandbox is requested, configure its provider and `REPOSITORIES` in
  `app/sandbox.py` using the [sandbox setup guide](../../../docs/agentcore.md).
  AgentCore needs an existing runtime, host AWS access, and an S3 checkpoint bucket.
  Set `SANDBOX_ENABLED = True` and the repository in code; set `SANDBOX_PROVIDER=agentcore`,
  runtime ARN and checkpoint bucket/prefix in the hosted environment. Do not attach
  an API disk or use PostgreSQL for checkpoint archives. Supply GitHub tokens at
  runtime and optional Bedrock overrides through the provider's `env`.
  Never put secret values in source.
- See [docs/scaling.md](../../../docs/scaling.md) for current scaling guidance.

## 2. Choose first deployment or update

Use the provider's status/list commands, saved project identifiers, and local
configuration to find an existing deployment. A failed health check does not mean
its resources are gone. Resolve authentication, permission, and network errors
before deciding to create anything. Link an existing project where required.

For a new deployment, explain which resources will be created, their billing,
and the actual teardown command and data it deletes. Run the README's first-deploy
procedure with the intended account and target explicitly selected.
For owned infrastructure, configure its public URL and JWT key before first boot.

For an update, follow the README's code and environment update commands. Read the
scripts to establish their order and whether updating settings also triggers a
redeploy. Use flags such as `--no-deploy` only when implemented by that script.
If a command fails, inspect existing resources and any partial settings changes
before retrying. Do not create a second project to recover from a failed deploy.

## 3. Complete authentication and settings

Without a key, `up.sh` saves the public URL and exits with status 2 before deploying the API.

In [AgentOS](https://os.agno.com/?ref=railway-template), the person creates a **Live**
connection with the public URL, enables JWT authorization for it (when connecting, or later
from the OS Settings page) and copies the public verification key.

Save the quoted multiline `JWT_VERIFICATION_KEY` in `.env.production`. Run
`./scripts/railway/env-sync.sh .env.production --no-deploy`, then `./scripts/railway/redeploy.sh`.

Check that `AGENTOS_URL` is the Railway service’s public HTTPS URL without a trailing slash.
The scheduler and MCP sign-in use this URL.
Check how this provider clears remote variables; removing a local line may not
remove the saved value. Database credential rotation is separate from updating
API settings. Disable a sandbox by setting `SANDBOX_ENABLED = False` in `app/sandbox.py` and
redeploying.

To connect Claude or ChatGPT, add `<AGENTOS_URL>/mcp` in the client, sign in with Agno
and approve the connection. Use the same public origin registered in the AgentOS UI.
Coding clients can use `uvx agno connect --url <AGENTOS_URL>`. People who previously
connected with a shared secret will need to reconnect and sign in.

## 4. Verify and hand over

- `/health` answers and `/docs` loads.
- `/agents` with no token is refused.
- The AgentOS UI connects and Super Agent answers the person. New users get the `platform`
  role by default and can use Super Agent. Before onboarding external users, set
  `default_role` to `member` in [app/auth.py](../../../app/auth.py) and redeploy.
  Grant `platform` access as needed in the AgentOS UI or through the `/authz` API.
- With MCP set up: a POST to `/mcp` with no token is refused and the person's client
  connects. A plain `GET /mcp` shows nothing either way.

Production has its own database. Agents built by Super Agent locally, documents and CompanyOS
records are not there until they are added there.

Inspect the provider logs. Check the MCP POST’s Bearer challenge and exercise an authenticated
request with an existing token.

Model prompts spend calls; report exactly what ran. Coding agent HTTP runs, delegation,
and Company Task completion need separate verification before claiming they work.

Provide the URL, verification results, and this repository's commands for code
updates, settings, logs, and teardown.

To enable hosted coding agents, follow [setup-coding-agents](../setup-coding-agents/SKILL.md).
