from albert.llm import LLM, LLMOutput
from albert.message import Role, Message
from albert.prompts import SystemPrompts
from openai import AsyncOpenAI
import os
from dotenv import load_dotenv


class OpenAI(LLM):
    """OpenAI LLM implementation."""
    def __init__(self, model_name: str, api_key: str):
        self.model_name = model_name
        self.api_key = api_key
        self.llm_api = AsyncOpenAI(api_key=self.api_key)

    @classmethod
    def create_llm(cls, config_path: str|None) -> "OpenAI":
        """Factory method to create an OpenAI LLM instance."""
        # Logic to read config file and extract model_name and api_key
        # If the model name isn't specified, default to "gpt-3.5-turbo"
        if config_path is not None and os.path.exists(config_path):
            load_dotenv(dotenv_path=config_path)
        model_name = os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo")
        api_key = os.getenv("OPENAI_API_KEY")
        if (api_key is None) or (api_key == ""):
            raise ValueError(f"OpenAI API key not found in {config_path} or environment variables.")
        return cls(model_name, api_key)
    
    async def generate(self, message: Message) -> "LLMOutput":
        llm_input = Message.new_message(SystemPrompts.LLMPrompt, from_old_msg=message).to_string()
        attempt = 0
        while True:
            response = await self.llm_api.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": llm_input}
                ]
            )
            try:
                return LLMOutput.parse_llm_output(response.choices[0].message.content)
            except Exception as e:
                if attempt >= 3:
                    raise e
                attempt += 1
                # If parsing fails, append an error message and retry
                llm_input += f"Error parsing LLM output: {e}. Please respond with valid JSON format"
                