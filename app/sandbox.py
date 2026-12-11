"""Sandboxes for coding agents."""

from collections.abc import Mapping
from os import getenv
from pathlib import Path

from agno.sandbox import Repository, Sandbox
from agno.sandbox.checkpoint import FileCheckpointStore
from agno.sandbox.docker import DockerSandbox

from app.company import UPSTREAM

SANDBOX_ENABLED = True
# Cloned repositories available in every sandbox. Can be empty.
REPOSITORIES: list[Repository] = [Repository(UPSTREAM, branch="template-demo")]
LOCAL_CHECKPOINTS = Path(__file__).resolve().parents[1] / "tmp" / "checkpoints"
# Maximum time in seconds for one coding agent turn. If it times out,
# the next turn starts from the last saved checkpoint.
TURN_SECONDS = 3 * 60 * 60
# AgentCore sandbox lifetime in seconds, including time to restore and save the workspace.
# Keep this at or below the runtime's MaxLifetime in scripts/aws.py.
AGENTCORE_LIFETIME_SECONDS = 4 * 60 * 60


def sandbox_provider() -> Sandbox | None:
    """Use the selected backend when sandboxes are enabled."""
    if not SANDBOX_ENABLED:
        return None

    provider = getenv("SANDBOX_PROVIDER", "docker")
    if provider == "docker":
        return docker_sandbox()
    if provider == "agentcore":
        runtime_arn = getenv("AGENTCORE_RUNTIME_ARN", "").strip()
        checkpoint_bucket = getenv("AGENTCORE_CHECKPOINT_BUCKET", "").strip()
        if not runtime_arn or not checkpoint_bucket:
            raise ValueError("AgentCore requires AGENTCORE_RUNTIME_ARN and AGENTCORE_CHECKPOINT_BUCKET.")
        return agentcore_sandbox(
            runtime_arn=runtime_arn,
            checkpoint_bucket=checkpoint_bucket,
            checkpoint_prefix=getenv("AGENTCORE_CHECKPOINT_PREFIX", "agentos/checkpoints/"),
        )
    raise ValueError("SANDBOX_PROVIDER must be 'docker' or 'agentcore'.")


def docker_sandbox(env: Mapping[str, str] | None = None) -> DockerSandbox:
    return DockerSandbox(
        image="agno-sandbox:local",
        network="isolated",
        workspace_mb=2048,
        checkpoints=FileCheckpointStore(LOCAL_CHECKPOINTS),
        env=sandbox_env(env),
        execution_timeout=TURN_SECONDS,
    )


def agentcore_sandbox(
    runtime_arn: str,
    checkpoint_bucket: str,
    checkpoint_prefix: str = "agentos/checkpoints/",
    env: Mapping[str, str] | None = None,
) -> Sandbox:
    from agno.sandbox.agentcore import AgentCoreSandbox
    from agno.sandbox.s3 import S3CheckpointStore

    return AgentCoreSandbox(
        runtime_arn=runtime_arn,
        checkpoints=S3CheckpointStore(
            bucket=checkpoint_bucket,
            prefix=checkpoint_prefix,
            region=getenv("AWS_REGION") or getenv("AWS_DEFAULT_REGION"),
        ),
        env=sandbox_env(env),
        lifetime=AGENTCORE_LIFETIME_SECONDS,
        execution_timeout=TURN_SECONDS,
    )


def sandbox_env(overrides: Mapping[str, str] | None = None) -> dict[str, str]:
    """Pass GitHub access and commit identity to coding sessions."""
    names = (
        "GH_TOKEN",
        "GIT_AUTHOR_NAME",
        "GIT_AUTHOR_EMAIL",
        "GIT_COMMITTER_NAME",
        "GIT_COMMITTER_EMAIL",
    )
    values = {name: value for name in names if (value := getenv(name))}
    values.update(overrides or {})
    return values
