"""
CompanyOS
=========
"""

from pathlib import Path

from agno.company import Goal, Routine, Source

from app.auth import routine_worker

ROOT = Path(__file__).resolve().parents[1]
# The upstream template for this AgentOS.
UPSTREAM = "https://github.com/agno-agi/agentos-railway"
UPSTREAM_PIN = "https://raw.githubusercontent.com/agno-agi/agentos-railway/main/pyproject.toml"


# Declared Routine instructions sync on deploy. Edits made in AgentOS are preserved on conflict.
MAINTENANCE = f"""\
Check whether the upstream template for this AgentOS is on a newer Agno version.

Compare the Agno pins in the local and upstream pyproject.toml files using Python package
version ordering (PEP 440). For a Git pin, use the package version only if a configured
Source provides Agno's manifest at that exact commit. Record the date, both pins and the
evidence in status.md. Stop if either version is unknown or the upstream version is equal or older.

For a newer release, propose one Task titled "Upgrade to Agno <target-version>". Call
intake_goal_source with the upstream template Source, its evidence link and content hash.
Always use proposal_key="upgrade-agno-<target-version>" for that release, including on later scans.

In the Task brief, ask a coding agent to compare {UPSTREAM} with this deployment,
apply the relevant updates and open a PR against this deployment's repository and branch.
Follow "Upgrading Agno" in AGENTS.md and explain which changes were included and why.
"""

goals = [
    Goal(
        id="this-agentos",
        name="AgentOS maintenance",
        objective="Propose an Agno upgrade when the upstream template pins a newer version than this deployment.",
        sources=[
            Source(type="website", reference=UPSTREAM_PIN),
            Source(type="git", reference=str(ROOT / "pyproject.toml")),
            # Remove this trial Source when Agno is pinned to a published version.
            Source(
                type="website",
                reference=(
                    "https://raw.githubusercontent.com/agno-agi/agno/"
                    "ec49f49b68c8d1426d81394431e21bb56f544198/libs/agno/pyproject.toml"
                ),
            ),
        ],
        routines=[
            # This routine runs on Agno's default routine executor: `miniagent`.
            Routine(
                enabled=True,
                auto_accept=False,
                service_account=routine_worker,
                # Mondays at 9am UTC.
                cron="0 9 * * 1",
                instructions=MAINTENANCE,
                name="agentos-maintenance",
            ),
        ],
        sync_on_deploy=True,
    ),
]
