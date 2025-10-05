# Albert: Agentic Coding Framework

Albert is an asynchronous agentic tool framework that allows ChatGPT to split a task into smaller pieces and spawn new agents to solve them.

## Features
- Output is a function of tools and prompts provided. You don't manually create agents dependency like the way langgraph does, since the LLM will decide when to do so! 

## Getting Started
1. Rename template_dot_env to .env and paste your API key there.
2. Run `pip install openai`
3. Run the agent: python example.py

## Project Structure
- `chat_agent.py`: Core agent logic
- `built_in_tools/`: (planned) Common tools and plugin modules

## Requirements
- Python 3.8+

---

*This project is in early development.*
