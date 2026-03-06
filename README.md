# Agentic AI Samples – Azure AI Foundry

A simple demo repository to test connectivity with **Azure AI Foundry**. It contains a script that sends a message to a Foundry Agent and prints the response — useful to verify that your project endpoint, API key, and agent are set up correctly.

## Repository Structure

```
Agentic-AI-samples/
├── .env.sample                       # Template for environment variables (with CLI helper commands)
├── .gitignore
├── requirements.txt                  # Python dependencies
├── README.md
└── samples-setup/
    └── test_foundry_agent.py         # Test script: send a message to a Foundry Agent
```

## Prerequisites

- **Python 3.9+**
- **Azure CLI** installed ([install guide](https://learn.microsoft.com/cli/azure/install-azure-cli))
- An **Azure AI Foundry project** with at least one **Agent** created

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd Agentic-AI-samples
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.sample .env
```

Fill in the values in `.env`. You can retrieve them using the **Azure CLI**:

```bash
# Log in to Azure
az login

# (Optional) List subscriptions and select the right one
az account list -o table
az account set --subscription "<subscription-name-or-id>"
```

#### Get the Project Endpoint

```bash
az ai project list --output table
az ai project show --name "<project-name>" --resource-group "<resource-group>" \
  --query "properties.endpoint" --output tsv
```

#### Get the API Key

```bash
az ai project key list --name "<project-name>" --resource-group "<resource-group>" \
  --query "primaryKey" --output tsv
```

#### Get the Agent ID

The Agent ID is found in the **AI Foundry Portal** → **Agents** → select your agent → copy the Agent ID.

#### Quick: Write `.env` in one go

```bash
PROJECT=<project-name>
RG=<resource-group>

cat > .env << EOF
AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=$(az ai project show --name $PROJECT --resource-group $RG --query "properties.endpoint" -o tsv)
AZURE_AI_FOUNDRY_API_KEY=$(az ai project key list --name $PROJECT --resource-group $RG --query "primaryKey" -o tsv)
AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT=gpt-4.1
AZURE_AI_FOUNDRY_AGENT_ID=<your-agent-id>
EOF
```

> Replace `<project-name>`, `<resource-group>`, and `<your-agent-id>` with your actual values.

## Run the Test

```bash
python samples-setup/test_foundry_agent.py
```

Expected output:

```
   Thread-ID: thread_abc123...
   Run Status: completed
answer:

Hello! I'm doing well, thank you...
```

## Environment Variables Reference

| Variable | Description | How to get it |
|---|---|---|
| `AZURE_AI_FOUNDRY_PROJECT_ENDPOINT` | Foundry project endpoint URL | `az ai project show ... --query "properties.endpoint"` |
| `AZURE_AI_FOUNDRY_API_KEY` | API key for authentication | `az ai project key list ... --query "primaryKey"` |
| `AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT` | Deployed model name (e.g. `gpt-4.1`) | Azure Portal → Foundry Project → Deployments |
| `AZURE_AI_FOUNDRY_AGENT_ID` | ID of the agent to talk to | AI Foundry Portal → Agents → Agent ID |

## Troubleshooting

| Error | Solution |
|---|---|
| `401 Unauthorized` | Check your API key in `.env` |
| `404 Not Found` | Verify the endpoint URL and agent ID |
| `429 Too Many Requests` | Wait a moment and retry |
| Agent run `failed` | Ensure the agent exists and is active in the Foundry Portal |

## Security

> **Never commit your `.env` file!** It contains secret API keys.
> The `.gitignore` already excludes it.