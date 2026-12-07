"""Reach Super Agent through MCP and, when configured, Slack."""

from os import getenv

from agno.os import AgentOS, MCPConfig


def attach_interfaces(agent_os: AgentOS) -> None:
    """Add Super Agent to the built-in MCP tools; optionally attach Slack."""
    manager = agent_os.manager
    if manager is None:
        raise RuntimeError("Super Agent must be configured before attaching interfaces.")
    agent_os.mcp = MCPConfig(
        tools=[
            manager.as_tool(
                name="super_agent",
                title="Super Agent",
                description="Talk to Super Agent on this AgentOS.",
            )
        ],
        default_tools=True,
    )
    token, secret = getenv("SLACK_BOT_TOKEN"), getenv("SLACK_SIGNING_SECRET")
    if token and secret:
        from agno.os.interfaces.slack import Slack

        agent_os.interfaces.append(
            Slack(
                team=manager,
                token=token,
                streaming=True,
                signing_secret=secret,
                authorize_senders=True,
                resolve_user_identity=True,
                loading_text="Pulling the thread...",
            )
        )
