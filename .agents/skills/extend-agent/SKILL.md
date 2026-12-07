---
name: extend-agent
description: Make a named change to an agent that already exists on this AgentOS, such as a new tool or MCP server, knowledge, memory or notes, different instructions or model, a fix for a known bug, or something new for agents built in Studio to use. Use when the person says what should change. When they want an agent better and have not said how, use improve. For a new agent use create-agent.
---

# Extend an agent

Your job is to make the change the person named to an agent on this platform, and show it
working with a request that uses it.

A good result is a small diff and one run where the change is visible: the new tool in the
run's tool calls, the document in the answer, the new instruction followed. If the request
leaves out something that changes the outcome, such as which agent or which account a tool
should use, ask; otherwise choose and say what you chose.

## Where each thing is changed

| What you want to change | Where it lives |
| --- | --- |
| An agent's instructions, tools or model | Its file in `agents/` |
| An agent built in Studio or by Super Agent | It has no file (`is_component` is true in `GET /agents`). Its owner asks Super Agent to change it; see below. A file with the same ID would hide it. |
| Super Agent's own instructions and tools | `OSManager(...)` in [`app/main.py`](../../../app/main.py). The rest of Super Agent, Platform Builder and Mini Agent belong to Agno. |
| The model every agent uses | [`app/settings.py`](../../../app/settings.py) |
| A coding agent's model and settings | [`agents/coding_agents.py`](../../../agents/coding_agents.py) |
| Remember each user | `learning=shared_learning`, from `app.registry`, and a line in the instructions on what to save |
| Search operator documents | `knowledge=shared_knowledge`, from `app.registry` (one object, not a list) |
| Keep notes | Add `shared_notes.tools(name="notes")` to `tools`, from `app.registry` |
| Search and read the web | Add `*get_web_tools()` to `tools`, from `app.registry`. With no key it works for light use; set `PARALLEL_API_KEY` for real use, because without it a shared endpoint rate-limits. |
| An MCP server | `MCPTools(url=...)` in `tools`, as `get_web_tools()` does |
| Make something available in Studio | Declare it in the `Registry(...)` in [`app/registry.py`](../../../app/registry.py) |
| Description and quick prompts | [`app/config.yaml`](../../../app/config.yaml) |
| A setting or credential | `.env`, and its name in [`example.env`](../../../example.env). Production has its own, set on your host. |
| A new dependency | `pyproject.toml`, then `./scripts/generate_requirements.sh` and rebuild both images |
| A Goal or a Routine | [`app/company.py`](../../../app/company.py) is read once, when the record is first created. Change a saved one in the Company page or ask Super Agent. |
| A schedule | Ask Super Agent |

## What is not obvious

- `app/main.py` imports every agent, so one bad import stops the whole platform, not one
  agent. Try a new import in the running API before you use it:
  `docker compose exec -T agentos-api python -c "from agno.tools.<module> import <Toolkit>"`.
  If `/health` stops answering after a save, the reason is in `docker compose logs agentos-api`.
- Look tools and their arguments up in the Agno docs (the `agno-docs` MCP in
  [`.mcp.json`](../../../.mcp.json)) for the version pinned in `pyproject.toml`. Names change
  between versions.
- What reloads on save and what needs a restart is in
  [`AGENTS.md`](../../../AGENTS.md#develop), with the command that sends an agent a request.
  For a change to a tool, read the run's tool calls, not only the answer.
- An agent with no file belongs to the user who asked for it (`user_id` in
  `GET /components/<id>`), and Super Agent refuses a change from anyone else. Have that
  person ask Super Agent, in the UI or with their `user_id`. The new version and its
  instructions can be read back from `GET /agents/<id>`.
- Learning is saved under the request's `user_id`, one memory per person, shared by Super
  Agent and every agent that uses `shared_learning`. A request with no `user_id` saves
  nothing and reports no error. To show memory working, tell the agent something as a test
  user, then ask again in a new session as that user and as a different one.
- Renaming or removing an agent leaves its saved sessions, schedules and Studio references
  behind. Check them first; [`AGENTS.md`](../../../AGENTS.md#production) says what to keep.

When several things about the agent are wrong and the person has not said which, that is
[improve](../improve/SKILL.md).
