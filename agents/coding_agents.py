"""
Coding agents
=============

Each coding agent has its own sign-in: a subscription when provided, or the API key.
Start with claude-1, codex-1, add claude-2, codex-2 when needed.
"""

from os import getenv
from pathlib import Path
from typing import Any

from agno.agents.claude import ClaudeAgent
from agno.agents.codex import CodexAgent

from app.sandbox import REPOSITORIES, sandbox_provider
from db import get_postgres_db

db = get_postgres_db()
sandbox = sandbox_provider()
cwd = str(Path(__file__).resolve().parents[1]) if sandbox is None else None


def credentials(parameter: str, setting: str) -> dict[str, Any]:
    """The coding agent's subscription when set.

    A sub that is present but empty is considered valid, so the run fails
    instead of quietly using the API key.
    """
    value = getenv(setting)
    return {} if value is None else {parameter: value}


def create_claude_agent(number: int = 1) -> ClaudeAgent:
    return ClaudeAgent(
        id=f"claude-{number}",
        name=f"Claude {number}",
        model="claude-fable-5-2",
        effort="medium",
        db=db,
        cwd=cwd,
        sandbox=sandbox,
        repositories=REPOSITORIES,
        system_prompt={"type": "preset", "preset": "claude_code"},
        permission_mode="auto",
        **credentials("oauth_token", f"CLAUDE_{number}_OAUTH_TOKEN"),
    )


def create_codex_agent(number: int = 1) -> CodexAgent:
    # On a ChatGPT sign-in (auth.json) this coding agent can only run one at a time.
    # Use an access token for concurrent sessions.
    return CodexAgent(
        id=f"codex-{number}",
        name=f"Codex {number}",
        model="gpt-6.2-astra",
        reasoning_effort="high",
        db=db,
        cwd=cwd,
        sandbox=sandbox,
        repositories=REPOSITORIES,
        # Codex wraps each command in a sandbox of its own, which cannot start inside a sandbox.
        sandbox_mode="workspace-write" if sandbox is None else "full-access",
        approval_mode="auto_review",
        # A ChatGPT sign-in includes the account's connected apps (GitHub, Gmail, Drive, Slack).
        # Switch them off: a coding agent reaches only what its sandbox and GH_TOKEN allow.
        config={"features": {"apps": False}},
        **credentials("auth_json", f"CODEX_{number}_AUTH_JSON"),
        **credentials("access_token", f"CODEX_{number}_ACCESS_TOKEN"),
    )
