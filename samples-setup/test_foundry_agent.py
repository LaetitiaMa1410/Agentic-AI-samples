import os
import sys
from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.core.credentials import AzureKeyCredential
from azure.ai.agents.models import MessageRole

load_dotenv()

endpoint = os.environ.get("AZURE_AI_FOUNDRY_PROJECT_ENDPOINT")
api_key = os.environ.get("AZURE_AI_FOUNDRY_API_KEY")
agent_id = os.environ.get("AZURE_AI_FOUNDRY_AGENT_ID")

if not endpoint or not api_key:
    print("Error: AZURE_AI_FOUNDRY_PROJECT_ENDPOINT und AZURE_AI_FOUNDRY_API_KEY müssen in .env gesetzt sein.")
    sys.exit(1)

if not agent_id:
    print(" Error: AZURE_AI_FOUNDRY_AGENT_ID muss in der .env gesetzt sein.")
    sys.exit(1)



# Create Foundry project client to access foundry resources
client = AIProjectClient(
    endpoint=endpoint,
    credential=AzureKeyCredential(api_key),
)

agents = client.agents
thread = agents.threads.create()

print(f"   Thread-ID: {thread.id}")

agents.messages.create(
    thread_id=thread.id,
    role=MessageRole.USER,
    content="Hello, how are you?",
)

# run agent
run = agents.runs.create_and_process(
    thread_id=thread.id,
    agent_id=agent_id,
)

print(f"   Run Status: {run.status}")

if run.status == "failed":
    print(f"Agent-Run failed: {run.last_error}")
    sys.exit(1)

# print messages from agent
messages = agents.messages.list(thread_id=thread.id)
for msg in messages.data:
    if msg.role == MessageRole.AGENT:
        for block in msg.content:
            if hasattr(block, "text"):
                print(f"answer:\n\n{block.text.value}")
                break
        break


# delete thread
agents.threads.delete(thread_id=thread.id)
