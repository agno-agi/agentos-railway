# Run multiple AgentOS API instances

Start with one always-on API instance. PostgreSQL holds sessions, CompanyOS records, schedules, and queued work. Add a second API instance when you need to serve more work concurrently.

## Prepare the first instance

1. **Share live run events and cancellation.** Use a Redis instance reachable by every API instance. Set `REDIS_URL` on the API service to its private connection URL. PostgreSQL continues to hold the durable queue.
2. **Share the scheduler credential.** Generate a random secret once and set it as `INTERNAL_SERVICE_TOKEN` on the API service. Use the same public `AGENTOS_URL`, JWT verification keys, and database for every instance. If you set `AGENTOS_MCP_SIGNING_KEY`, share that value too.
3. **Wire both settings into AgentOS.** Add `redis` to [pyproject.toml](../pyproject.toml) and run `./scripts/generate_requirements.sh`. In [app/main.py](../app/main.py), add `from os import environ` and use these arguments in the existing `AgentOS(...)` call. Reading the variables by name makes a missing production setting fail at startup. Local Compose can keep running without Redis.

   ```python
   queue=QueueConfig(durable=True, db=db, redis=environ["REDIS_URL"] if runtime_env != "dev" else None),
   internal_service_token=environ["INTERNAL_SERVICE_TOKEN"] if runtime_env != "dev" else None,
   ```

4. **Check the features you use.** For coding agents, point all instances at the same [AgentCore runtime and S3 checkpoints](agentcore.md). For legacy MCP clients that keep a transport session open, set `stateless=True` on the existing `MCPConfig` in [app/interfaces.py](../app/interfaces.py) if they can work without server-initiated requests or stream resumption. Clients using sessionless requests need no change.

## Add the second instance

Deploy those changes with one instance first. Check that a scheduled run completes and that PostgreSQL has room for another instance’s connections. Then set the API replica count to two in your deployment configuration. [Deployment instructions](../.agents/skills/deploy-platform/SKILL.md)

Through the public AgentOS URL, start a run, reconnect to its stream, and cancel it. Use the API logs for each instance to confirm one instance executed the run and another handled the cancellation. Also continue a saved conversation and open a file it generated.

When an instance is replaced, waiting jobs stay in PostgreSQL. Check the status of any run that was already executing before retrying it, especially if it could have sent a message or pushed a commit. A coding sandbox recovers files and session state from its last saved checkpoint.
