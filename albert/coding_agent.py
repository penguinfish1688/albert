from albert.tools import Tool
from albert.llm import LLM, LLMOutput
from albert.prompts import CLI
from albert.agent import BaseAgent
from albert.openai import OpenAI
from albert.message import Message, Role
from albert.prompts import SystemPrompts
import asyncio
import re as regex
from typing import Optional, List, Dict, Any, Tuple, Union


class CodingAgent(BaseAgent):
    """A coding agent that uses OpenAI as its LLM."""
    def __init__(
        self,
        name: str,
        user: Union["LLM", "CLI"],
        llm: "LLM",
        init_msg: Optional[Message] = None,
        tools: list[Tool] = None,
    ):
        self.name = name
        self.user = user
        self.llm = llm
        if init_msg is None and not isinstance(self.user, CLI):
            raise ValueError("Initial message must be provided if user LLM")
        self.main_msg = init_msg if init_msg is not None else Message.new_message("Initiating conversation.")
        self.tools = tools if tools is not None else []
        self.tools_map = {tool.name: tool for tool in self.tools}

    @classmethod
    def create_agent(
        cls,
        name: str,
        user: Union["LLM", "CLI"],
        llm: "LLM",
        init_msg: Optional[Message] = None,
        tools: list[Tool] = None,
    ) -> "CodingAgent":
        agent = cls(name, user, llm, init_msg, tools)
        return agent

    async def run(self, init_msg: Optional[Message] = None) -> "Message":
        """
        Main agent loop
        
        Notes: run vs. step
        Run distributes messages and designates their sources and destinations
        Step is a single interactions based on a message that has a source and a destination

        """
        print(f"Running CodingAgent: {self.name}")
        if init_msg is None:
            self.main_msg = Message.new_message("Initiating conversation.", src=Role.AGENT, dest=Role.USER)
        # Implement the main logic for the coding agent here.
        while True:
            self.main_msg = await self.get_user_response(self.main_msg) # Message is updated in place by default
            if self.main_msg.confirm_done():
                break
            self.main_msg.dest = Role.LLM
            while True:
                self.main_msg.content += self.tools_to_str()
                self.main_msg, llm_response = await self.get_llm_response(self.main_msg) # Message is updated in place by default
                if self.main_msg.confirm_done():
                    break
                self.main_msg.dest = Role.AGENT
                self.main_msg = await self.run_subagents(llm_response, self.main_msg)
                self.main_msg = self.run_tools(llm_response, self.main_msg)
                self.main_msg.dest = Role.LLM
                self.main_msg = Message.new_message(SystemPrompts.ToolOutputCheckPrompt, src=Role.AGENT,  dest=Role.LLM, from_old_msg=self.main_msg)

                

        
        # Get the LLM and tool output that led to the final proposal
        # If both USER and LLM confirm done, then the last two output is the final proposal
        final_proposal_msg = Message.new_message(str(self.main_msg[-3:]), src=Role.AGENT)
        return final_proposal_msg

    async def get_user_response(self, msg: Optional["Message"], append_msg: bool = True) -> "Message":
        """
        Asynchronously get user input and return a Message object.
        
        If append_msg is False, the response won't be appended to `msg`
        """
        if isinstance(self.user, CLI):
            cli_response = await self.user.read_cli()
            if append_msg:
                return Message.new_message(cli_response, src=Role.USER, from_old_msg=msg)
            else:
                return Message.new_message(cli_response, src=Role.USER)
        else:
            " It is a LLM instance"
            llm_response = await self.user.generate(msg)
            if append_msg:
                return Message.new_message(llm_response, src=Role.USER, from_old_msg=msg)
            else:
                return Message.new_message(llm_response, src=Role.USER)
            

    async def get_llm_response(self, msg: Optional["Message"], append_msg: bool = True) -> Tuple["Message", "LLMOutput"]:
    
        """Asynchronously get LLM response and return a Message object."""
        llm_response = await self.llm.generate(msg)
        print(llm_response)
        if append_msg and msg is not None:
            return Message.new_message(str(llm_response), src=Role.LLM, from_old_msg=msg), llm_response
        else:
            return Message.new_message(str(llm_response), src=Role.LLM), llm_response

    def list_tools(self):
        """List all registered tools."""
        return [tool.name for tool in self.tools]

    async def run_subagents(
        self, 
        llm_output: "LLMOutput", 
        msg: Optional["Message"] = None, 
        append_msg: bool = True
    ) -> "Message":
        """
        Run sub-agents as specified in the LLM output, concurrently.
        """

        async def run_single_subagent(subtask: dict) -> Tuple[str, Message]: #type: ignore
            assert isinstance(subtask["name"], str)
            assert isinstance(subtask["description"], str)
            sub_agent_name = subtask["name"]
            sub_agent_description = subtask["description"]
            sub_agent = CodingAgent.create_agent(
                name=sub_agent_name,
                user=self.llm,
                llm=self.llm,
                init_msg=Message.new_message(sub_agent_description, src=Role.AGENT, dest=Role.USER),
                tools=self.tools
            )
            sub_agent_output = await sub_agent.run()
            return sub_agent_name, sub_agent_output

        # Run all sub-agents concurrently
        results = await asyncio.gather(
            *(run_single_subagent(subtask) for subtask in llm_output.subtasks)
        )

        # Append all sub-agent outputs to the main message
        all_sub_agent_output = ""
        for sub_agent_name, sub_agent_output in results:
            all_sub_agent_output += f"Sub-task {sub_agent_name} completed with output:\n{sub_agent_output.content}\n\n"
        if append_msg and msg is not None:
            msg = Message.new_message(
                all_sub_agent_output,
                src=Role.AGENT,
                from_old_msg=msg
            )
            return msg
        else:
            msg = Message.new_message(
                all_sub_agent_output,
                src=Role.AGENT
            )
            return msg


    def run_tools(
        self, 
        llm_output: "LLMOutput", 
        msg: Optional["Message"] = None,
        append_msg: bool = True
    ) -> "Message":
        """
        Run tools returned by the LLM.
        """
        tools_output = "Executing tools:\n"
        try:
            for tool in llm_output.tools:
                tool_name = regex.match(r"(\w+)\((.*)\)", tool)
                if (tool_name is None) or (tool_name.group(1) not in self.tools_map):
                    tools_output += f"Tool {tool_name.group(1)} not found in registered tools.\n"
                    break
                try:
                    tools_output += f"{tool}:\n{eval(tool)}\n\n"
                except Exception as e:
                    tools_output += f"Error running {tool}:\n{e}"
                    break
        except:
            pass
        msg = None
        if append_msg and msg is not None:
            msg = Message.new_message(
                tools_output,
                src=Role.AGENT,
                from_old_msg=msg
            )
        else:
            msg = Message.new_message(
                tools_output,
                src=Role.AGENT
            )
        return msg
    
    def tools_to_str(self) -> str:
        """Convert the list of tools to a string representation."""
        if not self.tools:
            return "No tools available.\n"
        tools_str = "You can only use these tools:\n"
        for tool in self.tools:
            tools_str += str(tool) + "\n"
        return tools_str + "\n"