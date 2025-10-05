# albert/agent.py
# Core agent class for the Albert agentic coding framework
from abc import ABC, abstractmethod
from albert.tools import Tool
from albert.llm import LLM
from albert.prompts import CLI
from albert.openai import OpenAI
from albert.message import Message
from typing import Union
import asyncio


class BaseAgent(ABC):
    """Abstract base class for all agents."""
    @classmethod
    @abstractmethod
    def create_agent(
        cls, 
        name: str,
        user: Union["LLM", "CLI"],
        llm: "LLM",
        tools: list[Tool] = None,
    ) -> "BaseAgent":
        """Factory method to create an agent instance."""
        pass
    
    @abstractmethod
    async def run(self):
        """Main agent loop (to be implemented)."""
        pass

    @abstractmethod
    async def get_user_response(self, msg: "Message") -> "Message":
        """Asynchronously get user input and return a Message object."""
        pass
    
    @abstractmethod
    async def get_llm_response(self, msg: "Message") -> "Message":
        """Asynchronously get LLM response and return a Message object."""
        pass

    @abstractmethod
    async def run_tools(self, msg: "Message") -> "Message":
        """Run tools based on the message and return an updated Message object."""
        pass

    @abstractmethod
    async def run_subagents(self, msg: "Message") -> "Message":
        """Run a sub-agent based on the message and return an updated Message object."""
        pass




