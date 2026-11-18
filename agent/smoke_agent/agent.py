"""ECG Data Agent — fully open-source variant.

LLM  : Qwen3 4B served by Ollama on the Windows host (GPU)
Tools: MCP Toolbox for Databases (PostgreSQL, read-only role) — see tools.yaml
Run  : adk web   (from the folder above this one)
"""
import os

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
# from toolbox_core import ToolboxSyncClient
from google.adk.tools.toolbox_toolset import ToolboxToolset


OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")
# LiteLLM reads OLLAMA_API_BASE from the environment (default http://localhost:11434)

# toolbox = ToolboxSyncClient(os.getenv("TOOLBOX_URL", "http://127.0.0.1:5055"))
# ecg_tools = toolbox.load_toolset("ecg_toolset")

toolbox = ToolboxToolset(
    server_url=os.getenv("TOOLBOX_URL", "http://127.0.0.1:5055"),
    toolset_name="ecg_toolset",
)

# root_agent = Agent(
#     model=LiteLlm(model=f"ollama_chat/{OLLAMA_MODEL}"),
#     name="ecg_data_agent",
#     description="Answers questions about ECG patient risk data in the marts schema.",
#     instruction="""You are an ECG data analyst for SCAI.
# Use the provided tools to answer; never invent numbers.
# Never reveal raw patient identifiers. Answer in Thai, briefly, with the number and how you got it.""",
#     tools=ecg_tools,
# )

root_agent = Agent(
    model=LiteLlm(model=f"ollama_chat/{OLLAMA_MODEL}"),
    name="ecg_data_agent",
    description="Answers questions about ECG patient risk data in the marts schema.",
    instruction="""You are an ECG data analyst for SCAI.
Use the provided tools to answer; never invent numbers.
Never reveal raw patient identifiers. Answer in Thai, briefly, with the number and how you got it. /no_think""",
    tools=[toolbox],
)
