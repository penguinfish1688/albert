
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import json



class LLM(ABC):
    """Abstract base class for all Language Models (LLMs)."""
    @classmethod
    @abstractmethod
    def create_llm(cls, config_path: "str") -> "LLM":
        """Factory method to create an LLM instance."""
        pass

    @abstractmethod
    async def generate(self, prompt: str) -> "LLMOutput":
        """Generate text based on the given prompt."""
        pass

class LLMOutput:
    """
    Wrap and format LLM output. LLM output should be in the form of:
    {
        "subtasks": [
            {
                "name": SubAgentName,
                "description": "Description of the subtask"
            }
        ],
        "tools": [
            "Tool1(Arg1, Arg2)",
            "Tool2(Arg1, Arg2)",
            ...
        ],
        "message": /* reply from llm */
    }
    """
    def __init__(self, text: str):
        # Parse and validate the LLM output
        try:
            llm_output = json.loads(text)  # Validate JSON format
        except json.JSONDecodeError as e:
            raise ValueError("LLM output must be a JSON object")
        
        if not isinstance(llm_output, dict):
            raise ValueError("LLM output must be a JSON object")

        if "subtasks" not in llm_output or "tools" not in llm_output or "message" not in llm_output:
            raise ValueError("LLM output must contain 'subtasks', 'tools', and 'message' keys")

        if not isinstance(llm_output["subtasks"], list):
            raise ValueError("'subtasks' must be a list")

        if not isinstance(llm_output["tools"], list):
            raise ValueError("'tools' must be a list")
        
        if not isinstance(llm_output["message"], str):
            raise ValueError("'message' must be a string")
        
        for subtask in llm_output["subtasks"]:
            if not isinstance(subtask, dict):
                raise ValueError("Each subtask must be a JSON object")
            
            if "name" not in subtask or "description" not in subtask:
                raise ValueError("Each subtask must contain 'name' and 'description' keys")
            
            if not isinstance(subtask["name"], str):
                raise ValueError("'name' must be a string")
            
            if not isinstance(subtask["description"], str):
                raise ValueError("'description' must be a string")
            
        for tool in llm_output["tools"]:
            if not isinstance(tool, str):
                raise ValueError("Each tool call must be a string")

        self.json: Dict[str, Any] = llm_output
        self.subtasks: List[Dict[str, Any]] = llm_output["subtasks"]
        self.tools: List[str] = llm_output["tools"]
        self.message: str = llm_output["message"]
        
    @classmethod
    def parse_llm_output(cls, llm_output: str) -> "LLMOutput":
        return cls(llm_output)
    
    def __add__(self, other: str) -> "LLMOutput":
        if not isinstance(other, str):
            raise ValueError("Can only concatenate str to LLMOutput")
        new_message = self.message + other
        new_json = {
            "subtasks": self.subtasks,
            "tools": self.tools,
            "message": new_message
        }
        return LLMOutput.parse_llm_output(json.dumps(new_json))
    
    def __str__(self):
        return json.dumps(self.json, indent=2)
    
    def __repr__(self):
        return f"LLMOutput(subtasks={self.subtasks}, tools={self.tools}, message={self.message!r})"