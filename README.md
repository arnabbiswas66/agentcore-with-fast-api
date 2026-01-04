# AgentCore with FastAPI

A custom Amazon Bedrock AgentCore agent implementation built with FastAPI and LangChain. This project demonstrates how to create and deploy a custom agent to Amazon Bedrock AgentCore Runtime without using the starter toolkit.

## Overview

This project implements a custom agent that follows the [Amazon Bedrock AgentCore Runtime requirements](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/getting-started-custom.html). The agent is built using FastAPI as the web framework and LangChain for AI agent capabilities, containerized as an ARM64 Docker image for deployment to AgentCore Runtime.

### Key Features

- **FastAPI-based agent server** with required `/invocations` and `/ping` endpoints
- **LangChain integration** for AI agent processing using OpenAI models
- **ARM64 Docker container** compatible with Amazon Bedrock AgentCore
- **Deployment scripts** for ECR and AgentCore Runtime
- **Local testing support** for development

## Project Structure

### Key Files

#### `agent.py`
**Purpose**: Main FastAPI application that implements the agent server.

**Key Components**:
- FastAPI application with required endpoints
- LangChain agent initialization using OpenAI's GPT-4o-mini model
- `/invocations` POST endpoint: Processes agent requests with user prompts
- `/ping` GET endpoint: Health check endpoint required by AgentCore
- Error handling and response formatting

**Usage**: 
- Run locally: `uvicorn agent:app --host 0.0.0.0 --port 8080`
- The agent expects requests in the format: `{"input": {"prompt": "your question here"}}`

#### `Dockerfile`
**Purpose**: ARM64 container configuration for deploying the agent to AgentCore Runtime.

**Key Features**:
- Uses `uv` package manager with Python 3.11 ARM64 base image
- Installs dependencies from `pyproject.toml` and `uv.lock`
- Exposes port 8080 (required by AgentCore)
- Runs the FastAPI application using uvicorn

**Usage**: 
- Build: `docker buildx build --platform linux/arm64 -t my-agent:arm64 --load .`
- Test locally: `docker run --platform linux/arm64 -p 8080:8080 my-agent:arm64`

#### `deploy_agent.py`
**Purpose**: Script to deploy the agent container to Amazon Bedrock AgentCore Runtime.

**Functionality**:
- Creates an agent runtime using the `bedrock-agentcore-control` client
- Configures the container URI from ECR
- Sets up network configuration (PUBLIC mode)
- Associates an IAM role for runtime permissions

**Usage**: 
- Update the `containerUri`, `roleArn`, and `region_name` with your values
- Run: `python deploy_agent.py` or `uv run deploy_agent.py`

#### `invoke_agent.py`
**Purpose**: Script to test and invoke the deployed agent via AgentCore Runtime.

**Functionality**:
- Sends requests to the deployed agent using `bedrock-agentcore` client
- Formats payload according to AgentCore requirements
- Handles response parsing and display

**Usage**: 
- Update `agentRuntimeArn` and `region_name` with your values
- Ensure `runtimeSessionId` is 33+ characters
- Run: `python invoke_agent.py` or `uv run invoke_agent.py`

#### `pyproject.toml`
**Purpose**: Python project configuration and dependency management.

**Dependencies**:
- `fastapi`: Web framework for the agent server
- `langchain` & `langchain-openai`: AI agent framework and OpenAI integration
- `uvicorn`: ASGI server for running FastAPI
- `pydantic`: Data validation
- `boto3`: AWS SDK for deployment and invocation scripts

#### `.gitignore`
**Purpose**: Excludes Python cache files, build artifacts, virtual environments, and environment files from version control.

## Prerequisites

- Python 3.11+
- `uv` package manager (or pip/poetry)
- Docker with buildx support
- AWS CLI configured with appropriate credentials
- AWS account with:
  - ECR repository access
  - Bedrock AgentCore permissions
  - IAM role for AgentCore Runtime

## Setup

1. **Install dependencies**:
   ```bash
   uv sync
   ```

2. **Configure environment variables**:
   - Create a `.env` file with your OpenAI API key
   - Ensure AWS credentials are configured

3. **Test locally**:
   ```bash
   uv run uvicorn agent:app --host 0.0.0.0 --port 8080
   ```

4. **Test endpoints**:
   ```bash
   # Health check
   curl http://localhost:8080/ping
   
   # Invoke agent
   curl -X POST http://localhost:8080/invocations \
     -H "Content-Type: application/json" \
     -d '{"input": {"prompt": "What is artificial intelligence?"}}'
   ```

## IAM Role Setup

Before deploying to AgentCore Runtime, you need to create an IAM role named `AgentRuntimeRole` (or use a custom name and update `deploy_agent.py` accordingly).

### Create the IAM Role

1. **Create the role** in the IAM console or using AWS CLI:
   ```bash
   aws iam create-role --role-name AgentRuntimeRole --assume-role-policy-document file://trust-policy.json
   ```

2. **Attach the permissions policy**:
   ```bash
   aws iam put-role-policy --role-name AgentRuntimeRole --policy-name AgentRuntimePermissions --policy-document file://permissions-policy.json
   ```

### Trust Relationship Policy

The trust relationship allows the Bedrock AgentCore service to assume the role. Save this as `trust-policy.json`:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "Service": "bedrock-agentcore.amazonaws.com"
            },
            "Action": "sts:AssumeRole"
        }
    ]
}
```

### Permissions Policy

The permissions policy grants the role access to ECR and CloudWatch Logs. Save this as `permissions-policy.json`:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "ecr:GetAuthorizationToken",
                "ecr:BatchCheckLayerAvailability",
                "ecr:GetDownloadUrlForLayer",
                "ecr:BatchGetImage"
            ],
            "Resource": "*"
        },
        {
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents"
            ],
            "Resource": "arn:aws:logs:*:*:*"
        }
    ]
}
```

**Note**: Replace `AgentRuntimeRole` in `deploy_agent.py` with your role ARN (format: `arn:aws:iam::<account-id>:role/AgentRuntimeRole`).

## Deployment

### 1. Build Docker Image

```bash
# Setup buildx (if not already done)
docker buildx create --use

# Build ARM64 image
docker buildx build --platform linux/arm64 -t my-agent:arm64 --load .
```

### 2. Push to ECR

```bash
# Create ECR repository (if needed)
aws ecr create-repository --repository-name my-fast-agent --region us-east-1

# Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and push
docker buildx build --platform linux/arm64 \
  -t <account-id>.dkr.ecr.us-east-1.amazonaws.com/my-fast-agent:latest \
  --push .
```

### 3. Deploy to AgentCore Runtime

Update `deploy_agent.py` with your ECR URI and IAM role ARN, then run:

```bash
uv run deploy_agent.py
```

### 4. Invoke the Agent

Update `invoke_agent.py` with your agent runtime ARN, then run:

```bash
uv run invoke_agent.py
```

## AgentCore Requirements

This implementation adheres to the [Amazon Bedrock AgentCore requirements](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/getting-started-custom.html):

- ✅ **Platform**: ARM64 (`linux/arm64`)
- ✅ **Endpoints**: `/invocations` (POST) and `/ping` (GET)
- ✅ **Port**: 8080
- ✅ **Container**: Docker image deployed to ECR
- ✅ **Response Format**: JSON with `output` key containing agent response

## Response Format

The agent returns responses in the following format:

```json
{
  "output": {
    "message": "Agent response text",
    "timestamp": "2025-01-13T01:48:06.740668"
  }
}
```

## References

- [Amazon Bedrock AgentCore - Get Started Without Starter Toolkit](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/getting-started-custom.html)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Documentation](https://python.langchain.com/)

## License

[Add your license here]

