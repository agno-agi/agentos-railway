"""
AgentOS Entrypoint
==================
"""

from os import getenv
from pathlib import Path
from typing import Any

from agno.compaction import Compaction
from agno.job_queue import QueueConfig
from agno.os import AgentOS, AgentOSAuth, CompanyConfig, OSManager

from agents.coding_agents import create_claude_agent, create_codex_agent
from app.auth import authorization, user_directory
from app.company import goals
from app.interfaces import attach_interfaces
from app.registry import get_github_tools, get_web_tools, registry, shared_knowledge, shared_learning, shared_notes
from app.settings import super_agent_model
from db import get_postgres_db
from workflows.merge_ready import merge_ready_instructions, merge_ready_workflows

runtime_env = getenv("RUNTIME_ENV", "prd")
agentos_url = getenv("AGENTOS_URL", "http://127.0.0.1:8000")
agentos_root = Path(__file__).resolve().parent.parent
db = get_postgres_db()

agents: list[Any] = [
    create_claude_agent(),
    create_codex_agent(),
]

# "PR to merge-ready": registered when both coding agents above are enabled and run in sandboxes.
workflows = merge_ready_workflows(agents)

agent_os = AgentOS(
    # Platform components
    agents=agents,
    workflows=workflows or None,
    registry=registry,
    filesystem=[shared_notes],
    knowledge=[shared_knowledge],
    # Platform configuration
    db=db,
    mcp=True,
    tracing=True,
    scheduler=True,
    queue=QueueConfig(durable=True, db=db),
    scheduler_base_url=agentos_url,
    config=str(agentos_root / "app" / "config.yaml"),
    # Platform access
    user_isolation=True,
    mcp_auth=AgentOSAuth.from_env() if runtime_env != "dev" else None,
    user_directory=user_directory,
    authorization=authorization if runtime_env != "dev" else False,
    # Super Agent
    manager=OSManager(
        # Super Agent sends proactive updates to the Slack channel set in AGENTOS_PROACTIVE_CHANNEL.
        proactive=True,
        model=super_agent_model(),
        instructions=merge_ready_instructions(workflows),
        # The tools Super Agent can use itself: web search, and GitHub tools when a token is set.
        tools=[*get_web_tools(), *get_github_tools()],
        root=agentos_root,
        notes=shared_notes,
        learning=shared_learning,
        # A long conversation is summarized if it's over 100,000 tokens at the start of the run.
        # A request that the model refuses as too long is summarized and sent again.
        compaction=Compaction(compact_at_tokens=100_000, on_context_overflow=True),
    ),
    # CompanyOS
    company=CompanyConfig(
        goals=goals,
        model=super_agent_model(),
    ),
)
attach_interfaces(agent_os)
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(app="app.main:app", host="127.0.0.1", port=8000, reload=False)
