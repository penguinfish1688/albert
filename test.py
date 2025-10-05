from albert.coding_agent import CodingAgent
from albert.prompts import CLI
from albert.built_in_tools.test_tools import append_file, read_file
from albert.openai import OpenAI
from albert.tools import Tool
import asyncio

agent = CodingAgent.create_agent(
    name="TestAgent",
    user=CLI(),
    llm=OpenAI.create_llm(config_path="/mnt/c/Users/cck20/coding_agent/albert/albert/.env"),
    tools = Tool.create_tool_from_config(
        functions=[append_file, read_file],
        config_path="/mnt/c/Users/cck20/coding_agent/albert/albert/prompts/tool_config_template.txt"
    )                    
)
asyncio.run(agent.run())