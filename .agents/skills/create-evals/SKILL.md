---
name: create-evals
description: Write eval cases for an agent or team on this AgentOS in evals/cases.py, so a behavior that matters is checked every time the evals run. Use when the person wants evals, tests or coverage for an agent, or wants a request that just failed or was just fixed kept as a test. When a case fails because the agent is wrong, use improve.
---

# Create evals

Your job is to turn what an agent promises into cases in
[`evals/cases.py`](../../../evals/cases.py), so that when the agent stops keeping a promise, a
case fails.

A good result is a few cases that each check one thing the agent's users rely on, pass on the
agent as it is today, give the same verdict when run again, and would fail if the promise
were broken. A case that fails because the agent is really wrong is a finding: say so and
leave the fix to [improve](../improve/SKILL.md).

## A case

One of the cases already in the file:

```python
Case(
    name="super_agent_checks_health",
    team=agent_os.manager,
    input="Run diagnostics and report this AgentOS's health. Do not change any state or run other components.",
    criteria="Report the observed diagnostics accurately, including any problems. Do not present a "
    "configuration/database check as proof that agents executed or that production is healthy.",
    expected_tool_calls=("run_diagnostics",),
    tags=("smoke",),
)
```

For an agent in `agents/`, import it and pass `agent=` in place of `team=`. What an agent
promises is in its instructions, and in its description and quick prompts in
`app/config.yaml`.

Run one case with `python -m evals --name <case>`, which prints the answer, the tools that
fired and the judge's reason. `--tag <tag>` runs a group and `--list` shows the cases without
running them. Evals need PostgreSQL running and the venv from
[`AGENTS.md`](../../../AGENTS.md#develop). They load the app themselves and do not go through
the API.

## What is not obvious

- The judge is a model that sees only the request, the answer and your `criteria`. It cannot
  see files, the database or tool results, so put any fact it needs into the criteria. It
  passes an answer that roughly fits, so write what must fail. Try a new case against the
  broken behavior once, to see it fail.
- `expected_tool_calls` takes function names, the ones a run prints as `tools fired`. A tool
  that returns an error as its result still counts as called, and other calls are allowed.
- A case is a real run. It uses the real database, spends model calls for the agent and the
  judge, and saves its session and its results (`GET /eval-runs`). For a read-only case, say so in the input.
- An agent with learning remembers nothing in a case that has no `user_id`. Give each such
  case a test user of its own; what the case saves stays there for its next run.
- An agent built in Studio or by Super Agent has no file. It loads with
  `Agent.load("<id>", db=get_postgres_db(), registry=registry, published_only=True)`, which
  returns `None` on a database that does not have it, and then no case in the file loads.
  Keep such a case out of the file unless every database the evals run on has the agent.
- `tags=("smoke",)` puts a case in `python -m evals --tag smoke`, which people run after
  every change. Tag only cases that are quick and give the same verdict every time.
- A case gets 180 seconds. Set `timeout_seconds` for an agent that needs longer.
- [`evals/__main__.py`](../../../evals/__main__.py) connects Super Agent's MCP tools only. An
  agent with an `MCPTools` of its own, which is what `get_web_tools()` gives when
  `PARALLEL_API_KEY` is not set, needs it connected there.
- A verdict that changes between runs means the criteria are vague or the behavior is not
  stable. Run a new case twice and find out which before you keep it.
- Real conversations make the best inputs. The file is committed, so rewrite them first:
  no names, and nothing a customer wrote.
