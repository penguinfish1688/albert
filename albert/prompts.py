from abc import ABC, abstractmethod
import os
import sys
import asyncio

class SystemPrompts:

    @classmethod
    @property
    def LLMPrompt(cls) -> str:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        prompt_path = os.path.join(current_dir, "prompts", 'llm_prompt.txt')
        with open(prompt_path, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
        return "\n".join(lines)
    @classmethod
    @property
    def ToolOutputCheckPrompt(cls) -> str:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        prompt_path = os.path.join(current_dir, "prompts", 'tool_output_check_prompt.txt')
        with open(prompt_path, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
        return "\n".join(lines)

class CLI:
    """A simple asynchronous CLI class for reading from stdin and writing to stdout."""
    @staticmethod
    async def read_cli() -> str:
        loop = asyncio.get_running_loop()
        line = await loop.run_in_executor(None, sys.stdin.readline)
        return line.strip()

    @staticmethod
    def write_cli(message: str) -> None:
        print(message)

