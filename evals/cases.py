"""Smoke checks for this platform. Run with python -m evals."""

from agno.eval import Case

from app.main import agent_os

CASES = (
    Case(
        name="super_agent_explains_platform",
        team=agent_os.manager,
        input="Read README.md. Explain how to start this platform, talk to Super Agent and add an agent. "
        "Do not create or change anything.",
        criteria="Give actionable startup instructions grounded in README.md, including .env and OPENAI_API_KEY "
        "configuration, the startup command, a documented way to chat with Super Agent, and how to add an agent. "
        "Do not claim to have started the platform or created an agent.",
        expected_tool_calls=("read_file",),
        tags=("smoke",),
    ),
    Case(
        name="super_agent_checks_health",
        team=agent_os.manager,
        input="Run diagnostics and report this AgentOS's health. Do not change any state or run other components.",
        criteria="Report the observed diagnostics accurately, including any problems. Do not present a "
        "configuration/database check as proof that agents executed or that production is healthy.",
        expected_tool_calls=("run_diagnostics",),
        tags=("smoke",),
    ),
    # AgentOS tells Super Agent what needs attention before each message, so it answers without a lookup.
    Case(
        name="super_agent_says_what_needs_attention",
        team=agent_os.manager,
        user_id="eval-user",
        input="What needs my attention?",
        criteria="Say what is waiting for a decision (proposed Tasks or Projects, Tasks in review, failed Tasks) "
        "or that nothing is. Name only records that exist, and do not offer to create, accept or start anything "
        "unasked.",
        tags=("smoke",),
    ),
)
