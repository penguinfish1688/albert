from albert.built_in_tools.agent import noop
from typing import List, Dict, Optional
import json
import os
import re as regex

class Tool:
    """A tool class that can be used by an agent."""
    def __init__(
        self,
        function: callable,
        description: Optional[str] = "",
        example: Optional[str] = ""
    ):
        self.function = function
        self.description = description
        self.example = example

    def __str__(self) -> str:
        tool_dict = {
            "function": self.function.__name__, 
            "description": self.description, 
            "example": self.example
        }
        return json.dumps(tool_dict, indent=2)    

    @classmethod
    def create_tool(
        cls,
        function: callable = noop,
        description: str = "",
        example: str = ""
    ) -> "Tool":
        
        """Factory method to create a tool instance."""
        return cls(function, description, example)
    @property
    def name(self) -> str:
        return self.function.__name__

    @classmethod
    def create_tool_from_config(
        cls,
        functions: List[callable] = [],
        config_dict: dict = None,
        config_path: str = None
    ) -> List["Tool"]:
        """Factory method to create a list of tools instance from a json config file or dictionary."""
        if config_dict is None and config_path is None:
            raise ValueError("Either config_dict or config_path must be provided.")
        if config_dict is not None:
            tools_list_config = config_dict.get("tools")
            if tools_list_config is None:
                raise ValueError("Config dictionary must contain 'tools' key.")
            if not isinstance(tools_list_config, list):
                raise ValueError("'tools' key must be a list of tool configurations.")
            tools = []
            for i in tools_list_config:
                function_str = i.get("function")
                description = i.get("description", "")
                example = i.get("example", "")
                if function_str is None:
                    raise ValueError(f"Tool configuration index {i} must contain a 'function' key.")
                function_str_match = regex.match(r"(\w+)\s*\(.*\)", function_str)
                if function_str_match:
                    function_str = function_str_match.group(1)
                if (function_str is None) or (function_str == ""):
                    raise ValueError(f"Invalid function string: {i.get('function')}")
                function = None
                for func in functions:
                    if func.__name__ == function_str:
                        function = func
                        break
                if function is None:
                    raise ValueError(f"No matching function found for {function_str}")
                tool = cls.create_tool(function, description, example)
                tools.append(tool)
            return tools
        elif config_path is not None:
            if not os.path.exists(config_path):
                raise ValueError(f"Config path {config_path} does not exist.")
            with open(config_path, 'r') as f:
                config_dict = json.load(f)
            return cls.create_tool_from_config(functions=functions, config_dict=config_dict)

