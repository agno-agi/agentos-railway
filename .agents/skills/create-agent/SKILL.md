---
name: create-agent
description: Add a new agent to this AgentOS as a Python file in agents/, register it and show it answering a real request on the running platform. Use when the person asks you to build, create or add an agent. To change an agent that already exists use extend-agent.
---

# Create an agent

Your job is to add one agent to this platform as a file in `agents/`, and show it doing its
job on the running stack.

A good result is an agent that answers a real request the way the person wanted, is listed by
`GET /agents`, and has a description in `GET /config` that tells Super Agent when to run it.
Build from what the person asked for and say what you chose: its name, its ID, its tools. Ask
only when the job itself is unclear or a tool needs a key that is not set.

Super Agent also builds agents when asked. Those are saved in the database of the platform it
was asked on, so one built locally does not exist in production. An agent in a file is
reviewed in git and deployed with this repository.

## A small working agent

`agents/meeting_notes.py`:

```python
"""
Meeting Notes
=============
"""

from agno.agent import Agent

from app.settings import default_model
from db import get_postgres_db

INSTRUCTIONS = """\
You turn raw meeting notes into the record people act on afterwards: what was decided and who
is doing what. Say only what the notes support.

A decision is something the meeting settled. A proposal, or a topic that was put off, is not:
list it under Open with what it is waiting for. An action item has an owner and a date. When
the notes give none, say so instead of choosing one.
"""

meeting_notes = Agent(
    id="meeting-notes",
    name="Meeting Notes",
    model=default_model(),
    db=get_postgres_db(),
    instructions=INSTRUCTIONS,
    add_history_to_context=True,
    num_history_runs=5,
)
```

- `id` is the name everything else uses: the URL `/agents/meeting-notes/runs`, the key in
  `app/config.yaml`, and what Super Agent calls it. Pick one nothing else has:
  `curl -s http://localhost:8000/agents | jq -r '.[].id'`. A file with the ID of an agent
  built in Studio hides that agent.
- `db=get_postgres_db()` saves its conversations, and the two history lines let a follow-up
  message see the earlier turns.
- It has no tools because it needs none. To search and read the web, import `get_web_tools`
  from `app.registry` and pass `tools=[*get_web_tools()]`. With no key it works for light
  use; set `PARALLEL_API_KEY` for real use, because without it the tools go through a shared
  endpoint that rate-limits. Memory of each user, documents, notes and MCP servers are in the
  table in [extend-agent](../extend-agent/SKILL.md). Say in the instructions what the agent
  does when a tool fails.

## Register it

In [`app/main.py`](../../../app/main.py), import it and add it to the `agents` list that is
already there. Keep everything that is in the list:

```python
from agents.meeting_notes import meeting_notes

agents: list[Any] = [
    ...,  # what is already here stays
    meeting_notes,
]
```

In [`app/config.yaml`](../../../app/config.yaml), under `manifest`, keyed by the ID:

```yaml
  meeting-notes:
    description: "Turns raw meeting notes into decisions and action items."
    quick_prompts:
      - "What can you do with my meeting notes?"
```

Super Agent reads this description to decide when to run the agent, so say what job it does.
`GET /agents` does not show it; `GET /config` does. Quick prompts are sent exactly as written
when someone clicks one in the UI, so each has to work with nothing added.

## Show it working

[`AGENTS.md`](../../../AGENTS.md#develop) has what reloads on save, the command that sends an
agent a request, and how to run `./scripts/validate.sh`. Send the agent a request like the
ones it will really get, and read the answer and the tool calls. `app/main.py` imports every
agent, so a mistake in the new file stops the whole platform: if `/health` stops answering,
the reason is in `docker compose logs agentos-api`.

Once it answers, it is in the Agents list of the [AgentOS UI](https://os.agno.com/?ref=railway-template),
at `POST /agents/<id>/runs`, behind the `run_agent` MCP tool, and Super Agent can run it by
name. To keep the request you tried as a test, use [create-evals](../create-evals/SKILL.md).
