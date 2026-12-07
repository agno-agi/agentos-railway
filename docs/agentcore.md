# Run coding agents with AWS AgentCore

AgentCore gives Claude Code and Codex a sandbox in your AWS account. AgentOS saves the workspace to S3 between turns so an agent can pick up where it left off, even in a fresh sandbox. Your AgentOS API can run on any host. Enable sign-in on the API before giving anyone access to a coding agent.

## Create the sandbox

You’ll need `uv`, Docker with Linux ARM64 build support, and an AWS profile that can provision CloudFormation, AgentCore, ECR, S3, and IAM resources. Set `AWS_PROFILE` and `AWS_REGION` in your local `.env`. If you use SSO, sign in with `aws sso login --profile <profile>`.

From the repository root, preview what the setup script will create. On a fresh checkout, run `./scripts/setup_venv.sh` and `source .venv/bin/activate` first.

```sh
scripts/aws.py plan
```

Check the account, region, and resource names in the plan. You can customize the deployment name, bucket, and checkpoint prefix in your local environment. [See example.env](../example.env).

When the plan looks right, run `scripts/aws.py apply`. This creates billable AWS resources, builds and publishes the sandbox image, and waits for the runtime to be ready. Run `scripts/aws.py status` any time to see the connection settings again.

## Connect AgentOS

1. Copy the environment settings printed by the script to the service running the AgentOS API. These select AgentCore and point the API to the AWS region, runtime, and S3 checkpoint location.
2. Give the API access to the runtime and checkpoint bucket. The script creates a scoped IAM user named in the `ApplicationUser` output. Create an access key for that user in IAM and save it as `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` in your API host’s secret settings. Keep your provisioning credentials local.
3. Add each coding agent’s API key or subscription credential to the same service. [Coding agent credentials](coding-agents.md#run-your-first-task)
4. Enable the agent’s import and factory call in [app/main.py](../app/main.py), set `SANDBOX_ENABLED = True` in [app/sandbox.py](../app/sandbox.py), and redeploy the API.

## Check that work survives a new sandbox

Open each enabled agent in the AgentOS UI and ask it to create `sandbox-check.txt` containing a random word. Ask it to read the file back and tell you the word. Let the turn finish so AgentOS can save the checkpoint.

On a test deployment, replace the API instance and stop the test sandbox session if it’s still running. In the same conversation, signed in as the same user, ask the agent to read the file again. It should return the original word. If the sandbox fails to start, check its CloudWatch logs. If the API can’t connect, compare its environment settings with `scripts/aws.py status`.

## Update or retire the sandbox

When the sandbox image, its dependencies, or the runtime lifetime changes, run `scripts/aws.py apply` before redeploying the API. Keep the deployment name, checkpoint bucket, and prefix stable so existing conversations can recover their work.

To retire the sandbox, disable the coding agents and redeploy the API first. Delete the application user’s access keys in IAM. In CloudFormation, delete `<DEPLOYMENT_NAME>-runtime` first, then `<DEPLOYMENT_NAME>-foundation`. AWS retains the S3 bucket and ECR repository. Delete those and any remaining CloudWatch logs when you’re finished with their contents.
