import os
import sys
import uuid
from dotenv import load_dotenv
from azure.ai.agents import AgentsClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import MessageRole

load_dotenv()

endpoint = os.environ.get("AZURE_AI_FOUNDRY_PROJECT_ENDPOINT")
agent_id = os.environ.get("AZURE_AI_FOUNDRY_AGENT_ID")
model = os.environ.get("AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT")

if not endpoint:
    print("Error: AZURE_AI_FOUNDRY_PROJECT_ENDPOINT must be set in .env.")
    sys.exit(1)

# Create Agents client — the agents route requires token auth (API keys are not supported)
client = AgentsClient(
    endpoint=endpoint,
    credential=DefaultAzureCredential(),
)

# If no agent ID is provided, or if it doesn't look like an SDK-created ID,
# create a temporary agent for testing purposes.
created_agent = None
if not agent_id or not agent_id.startswith("asst_"):
    if not model:
        print("Error: AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT must be set in .env "
              "(needed to create a temporary test agent).")
        sys.exit(1)
    if agent_id and not agent_id.startswith("asst_"):
        print(
            f"   Note: Agent ID '{agent_id}' is not SDK-compatible (must start with 'asst_').")
        print(f"   Creating a temporary agent using model '{model}' instead.")
    else:
        print(
            f"   No AGENT_ID set — creating a temporary agent using model '{model}'.")
    agent_name = f"connectivity-test-agent-{uuid.uuid4().hex[:8]}"
    created_agent = client.create_agent(
        model=model,
        name=agent_name,
        instructions="You are a helpful assistant. Keep answers brief.",
    )
    agent_id = created_agent.id
    print(f"   Temp Agent-ID: {agent_id}")

thread = client.threads.create()
print(f"   Thread-ID: {thread.id}")
print()

try:
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if user_input.lower() in ("exit", "quit", "q", "bye"):
            break

        if not user_input:
            continue

        client.messages.create(
            thread_id=thread.id,
            role=MessageRole.USER,
            content=user_input,
        )

        run = client.runs.create_and_process(
            thread_id=thread.id,
            agent_id=agent_id,
        )

        if run.status == "failed":
            print(f"\n   Run failed: {run.last_error}\n")
            continue

        # print the latest agent message
        for msg in client.messages.list(thread_id=thread.id):
            if msg.role == MessageRole.AGENT:
                for block in msg.content:
                    if hasattr(block, "text"):
                        print(f"\nAgent: {block.text.value}\n")
                        break
                break

        print("   (type 'exit' to quit)")
finally:
    # clean up
    print("\n   Cleaning up...")
    client.threads.delete(thread_id=thread.id)
    if created_agent:
        client.delete_agent(agent_id=created_agent.id)
        print("   (temporary agent deleted)")
    print("   Goodbye!")
