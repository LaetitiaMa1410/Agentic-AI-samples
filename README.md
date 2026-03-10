# Agentic AI Samples – Azure AI Foundry

A demo repository to test connectivity with **Azure AI Foundry**.
It contains an interactive chat script that talks to a Foundry Agent — useful to verify that your cloud setup works before building more complex applications.

### What is Azure AI Foundry?

Azure AI Foundry is Microsoft's platform for building AI-powered applications.
It hosts **Agents** — AI assistants backed by language models (like GPT) that you can
configure with custom instructions and tools. Think of it as a managed backend for
chat-based AI, so you don't have to run models yourself.

## Repository Structure

```
Agentic-AI-samples/
├── .devcontainer/
│   └── devcontainer.json             # Dev Container / Codespace configuration
├── .env.sample                       # Template for environment variables
├── .gitignore
├── requirements.txt                  # Python dependencies
├── README.md
└── samples-setup/
    └── test_foundry_agent.py         # Interactive chat script: talk to a Foundry Agent
```

## Prerequisites

| What you need | Why | How to get it |
|---|---|---|
| **Azure account** | To access Azure AI Foundry | [Free trial](https://azure.microsoft.com/free/) |
| **AI Foundry project** | A workspace that groups your models and agents | [Quickstart guide](https://learn.microsoft.com/azure/ai-foundry/quickstarts/get-started-code) |
| **A deployed model** | The AI model your agent will use (e.g. `gpt-4o`) | Created during the quickstart above, or via the Foundry Portal → Models → Deploy |

You do **not** need to create an Agent manually — the test script creates a temporary one automatically.

---

## Getting Started

Choose **one** of the two paths below. The Dev Container / Codespace path is recommended because it gives you a fully configured environment with zero manual setup.

### Option A – Dev Container / GitHub Codespace (recommended)

Everything (Python, Azure CLI, dependencies, extensions) is pre-configured. No manual installation needed.

#### Open in GitHub Codespaces

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://github.com/codespaces/new?repo=1174402755)

Click the badge above (or go to **Code → Codespaces → New codespace** on GitHub).

#### Open in a local Dev Container

1. If not already done, set up your environment by following the [official VS Code Dev Containers documentation](https://code.visualstudio.com/docs/devcontainers/containers#_installation).
2. Clone the repository:
   ```bash
   git clone <repo-url>
   ```
3. Open the folder in VS Code and click **"Reopen in Container"** when prompted (or run the command `Dev Containers: Reopen in Container`).

#### What happens automatically

When the container starts, the `postCreateCommand` runs:
- `pip install -r requirements.txt` — installs all Python dependencies
- `cp -n .env.sample .env` — creates a `.env` from the template (only if `.env` doesn't already exist)

**→ Continue with [Configure Environment Variables](#configure-environment-variables) below.**

---

### Option B – Manual local setup (without Dev Container)

Use this if you prefer to work directly on your host machine.

#### 1. Install prerequisites

- **Python 3.10+** ([download](https://www.python.org/downloads/))
- **Azure CLI** ([install guide](https://learn.microsoft.com/cli/azure/install-azure-cli))
- (Optional) **Azure Developer CLI** ([install guide](https://learn.microsoft.com/azure/developer/azure-developer-cli/install-azd))
- (Optional) **GitHub CLI** ([install guide](https://cli.github.com/))

#### 2. Clone the repository

```bash
git clone <repo-url>
cd Agentic-AI-samples
```

#### 3. Create a virtual environment & install dependencies

```bash
python -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows

pip install -r requirements.txt
```

#### 4. Copy the environment template

```bash
cp .env.sample .env
```

**→ Continue with [Configure Environment Variables](#configure-environment-variables) below.**

---

## Configure Environment Variables

> Both setup paths converge here. You now have dependencies installed and a `.env` file ready to fill in.

### Step 1 — Log in to Azure

```bash
az login --use-device-code
```

The command prints a URL and a one-time code. Open the URL in a browser where you
are **already signed in to the correct Azure account**, then enter the code.

```bash
# (Optional) If you have multiple subscriptions, pick the right one:
az account list -o table
az account set --subscription "<subscription-name-or-id>"
```

### Step 2 — Set your project details

Replace the values below with your own. You can find them in the
[AI Foundry Portal](https://ai.azure.com/) under your project.

```bash
RG="<your-resource-group>"          # Resource group name
RESOURCE="<your-foundry-resource>"  # AI Foundry resource name (also called "hub")
PROJECT="<your-project-name>"       # Project name inside the resource
MODEL_DEPLOYMENT="<your-model>"     # Name of the deployed model (e.g. gpt-5-nano)
```

> **Don't know these values?** Run the commands in the
> [Discover resources](#discover-resources) section below.

### Step 3 — Get the project endpoint

```bash
ENDPOINT=$(az cognitiveservices account project show \
  --name "$RESOURCE" --resource-group "$RG" --project-name "$PROJECT" \
  --query 'properties.endpoints."AI Foundry API"' -o tsv)
echo "$ENDPOINT"
```

### Step 4 — Write the `.env` file

```bash
cat > .env << EOF
AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=${ENDPOINT}
AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT=${MODEL_DEPLOYMENT}
AZURE_AI_FOUNDRY_AGENT_ID=
EOF
```

`AGENT_ID` is intentionally left empty — the test script will create a temporary agent for you.

**→ You're ready! Continue to [Run the Test](#run-the-test).**

## Run the Test

Make sure you are logged in (`az login --use-device-code`) before running the test.
The script authenticates with your Azure login — no API key needed.

```bash
python samples-setup/test_foundry_agent.py
```

The script opens an interactive chat. Type messages and press Enter to talk to the agent.
Type `exit` (or `quit`, `q`, `bye`) to end the session.

```
   No AGENT_ID set — creating a temporary agent using model 'gpt-5-nano'.
   Temp Agent-ID: asst_xyz789...
   Thread-ID: thread_abc123...

You: Hello, how are you?

Agent: Hi there! I'm here and ready to help. What would you like to chat about?

   (type 'exit' to quit)
You: exit

   Cleaning up...
   (temporary agent deleted)
   Goodbye!
```

---

## Advanced / Optional

The sections below are **not required** to run the test. They are useful if you need
to look up resource names, work with existing agents, or construct portal URLs.

### Discover resources

If you don't know your resource group, resource name, or project name, run the
commands below and copy the output values into the shell variables from
[Step 2](#step-2--set-your-project-details).

**1. Find your resource group and Foundry resource name:**

```bash
az cognitiveservices account list \
  --query "[?kind=='AIServices'].{name:name, rg:resourceGroup, location:location}" -o table
```

Example output:

```
Name              Rg              Location
----------------  --------------  -------------
my-foundry-hub    my-resource-grp swedencentral
```

Copy the values into the shell variables:
- **Rg** column → `RG="my-resource-grp"`
- **Name** column → `RESOURCE="my-foundry-hub"`

**2. Find your project name** (requires `RG` and `RESOURCE` from above):

```bash
az cognitiveservices account project list \
  --name "$RESOURCE" --resource-group "$RG" -o table
```

Copy the project name into `PROJECT="<name from the output>"`.

### Check (or create) the `gpt-5-nano` model deployment

The test script expects a model deployment called **`gpt-5-nano`**. Check whether it
already exists:

```bash
az cognitiveservices account deployment list \
  --name "$RESOURCE" --resource-group "$RG" \
  --query "[].{name:name, model:properties.model.name, sku:sku.name}" -o table
```

Look for a row where `name` is `gpt-5-nano`. If it's listed, you're all set.

**If `gpt-5-nano` is not in the list**, create it:

```bash
az cognitiveservices account deployment create \
  --name "$RESOURCE" --resource-group "$RG" \
  --deployment-name "gpt-5-nano" \
  --model-name "gpt-5-nano" \
  --model-version "2025-08-07" \
  --model-format OpenAI \
  --sku-name "GlobalStandard" \
  --sku-capacity 1
```

> **Tip:** If the model version shown above is not available in your region, list the
> available versions first:
>
> ```bash
> az cognitiveservices account list-models \
>   --name "$RESOURCE" --resource-group "$RG" \
>   --query "[?name=='gpt-5-nano'].{name:name, version:version}" -o table
> ```
>
> Then replace `--model-version` with the version returned.
> You can also browse available models in the
> [Foundry Portal → Models](https://ai.azure.com/) or the
> [Azure OpenAI model list](https://learn.microsoft.com/azure/ai-services/openai/concepts/models).

### Use an existing Agent ID

The test script creates a temporary agent by default. If you want to use an existing
one instead, put its ID in `.env`:

```
AZURE_AI_FOUNDRY_AGENT_ID=asst_abc123...
```

> **Note:** The ID must start with `asst_`. Agents created in the Foundry Portal UI
> have custom names (like `my-agent`) that the Python SDK cannot use directly.
> If you only have portal-created agents, leave the field empty.

To list existing SDK-compatible agents via the REST API:

```bash
TOKEN=$(az account get-access-token --resource https://ai.azure.com --query accessToken -o tsv)

curl -s "${ENDPOINT}/assistants?api-version=v1" \
  -H "Authorization: Bearer ${TOKEN}" | python3 -m json.tool
```

### Get an API Key

The test script doesn't need an API key (it uses your `az login` session), but
other tools or scripts might. To retrieve one:

```bash
az cognitiveservices account keys list \
  --name "$RESOURCE" --resource-group "$RG" \
  --query key1 -o tsv
```

### Open the Foundry Portal

```bash
# Azure Portal — resource management (keys, networking, RBAC)
RESOURCE_ID=$(az cognitiveservices account show \
  --name "$RESOURCE" --resource-group "$RG" --query id -o tsv)
echo "  → https://portal.azure.com/#@/resource${RESOURCE_ID}"

# AI Foundry Portal — agents, models, evaluations
PROJECT_ID=$(az cognitiveservices account project show \
  --name "$RESOURCE" --resource-group "$RG" --project-name "$PROJECT" \
  --query id -o tsv)
echo "  → https://ai.azure.com/managementCenter/project/overview?wsid=${PROJECT_ID}"
```

## Environment Variables Reference

| Variable | Required? | Description |
|---|---|---|
| `AZURE_AI_FOUNDRY_PROJECT_ENDPOINT` | **Yes** | Your project's endpoint URL (from `az cognitiveservices account project show`) |
| `AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT` | **Yes** | Name of the deployed model, e.g. `gpt-5-nano` |
| `AZURE_AI_FOUNDRY_AGENT_ID` | No | An existing agent ID (must start with `asst_`). Leave empty to auto-create |
| `AZURE_AI_FOUNDRY_API_KEY` | No | Not used by the test script, but may be needed by other tools |

## Troubleshooting

| Error | What it means | Fix |
|---|---|---|
| `401 Unauthorized` | Your Azure login expired or is missing | Run `az login --use-device-code` |
| `404 Not Found` | Wrong endpoint URL | Double-check `AZURE_AI_FOUNDRY_PROJECT_ENDPOINT` in `.env` |
| `429 Too Many Requests` | Rate limit hit | Wait a moment and retry |
| `Invalid 'assistant_id' … Expected 'asst'` | Agent ID is from the portal, not the SDK | Clear `AZURE_AI_FOUNDRY_AGENT_ID` in `.env` (the script will auto-create one) |
| Run status `failed` | The model deployment may be offline | Check the model exists in the Foundry Portal → Models → Deployments |

## Security

> **Never commit your `.env` file!** It contains secret API keys.
> The `.gitignore` already excludes it.