"""Reach Super Agent through MCP and, when configured, Slack."""

from collections.abc import Callable
from os import getenv

from agno.os import AgentOS, MCPConfig
from agno.tools.slack import SlackTools


def _slack_bot_token() -> str | None:
    # Both the interface and the tools turn on together.
    return getenv("SLACK_BOT_TOKEN") if getenv("SLACK_SIGNING_SECRET") else None


def get_slack_tools() -> list[Callable[..., str]]:
    token = _slack_bot_token()
    if not token:
        return []
    slack = SlackTools(token=token)
    return [slack.get_channel_history, slack.get_thread, slack.send_message, slack.send_message_thread]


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
    token = _slack_bot_token()
    if token:
        from agno.os.interfaces.slack import Slack

        agent_os.interfaces.append(
            Slack(
                team=manager,
                token=token,
                streaming=True,
                authorize_senders=True,
                resolve_user_identity=True,
                reply_to_thread_after_mention=True,
                loading_text="Pulling the thread...",
            )
        )
