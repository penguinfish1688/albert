from enum import Enum
import copy
from typing import Optional, List, Dict, Any

class Role(Enum):
    AGENT = "agent"
    LLM = "llm"
    USER = "user"

class Message:
    def __init__(
        self, 
        content: Any,
        src: Optional["Role"] = None, 
        dest: Optional["Role"] = None, 
    ) -> "Message":
        self.content_history = self.append_history(src, dest, content)

    @classmethod
    def new_message(
        cls, 
        content: Any,
        src: Optional["Role"] = None, 
        dest: Optional["Role"] = None, 
        from_old_msg: Optional["Message"] = None
    ) -> "Message":
        if from_old_msg is None:
            return cls(content, src, dest)
        else:
            new_msg = copy.deepcopy(from_old_msg)
            new_msg.src = src
            new_msg.dest = dest
            new_msg.append_history(content, src, dest)
            return new_msg

    def __getitem__(self, index):
        return self.content_history[index]
    
    def __len__(self):
        return len(self.content_history)
    
    def __repr__(self):
        return f"Message(content{self.content}, from {self.src} to {self.dest})"

    def to_string(self):
        str_msg = "Conversation History:\n"
        for idx, msg in enumerate(self.content_history):
            str_msg += f"{idx+1}. from {msg['src']} to {msg['dest']}:\n{str(msg['content'])}\n\n"
        return str_msg
    
    def to_list(self) -> List[Dict[str, str]]:
        return self.content_history
    

    @property
    def src(self) -> Optional["Role"]:
        if len(self.content_history) > 0:
            return Role(self.content_history[-1]['src'])
        return None

    @src.setter
    def src(self, value: "Role") -> None:
        if hasattr(self, 'content_history') and len(self.content_history) > 0:
            self.content_history[-1]['src'] = value

    @property
    def dest(self) -> Optional["Role"]:
        if len(self.content_history) > 0:
            return Role(self.content_history[-1]['dest'])
        return None
    
    @src.setter
    def dest(self, value: "Role") -> None:
        if hasattr(self, 'content_history') and len(self.content_history) > 0:
            self.content_history[-1]['dest'] = value
    
    @property
    def content(self) -> Any:
        if len(self.content_history) > 0:
            return self.content_history[-1]['content']
        return None
    
    @content.setter
    def content(self, value: Any) -> None:
        if hasattr(self, 'content_history') and len(self.content_history) > 0:
            self.content_history[-1]['content'] = value

    def append_history(
        self, 
        content: Any,
        src: Optional["Role"] = None, 
        dest: Optional["Role"] = None, 
    ) -> List[Dict[str, str]]:
        if not hasattr(self, 'content_history'):
            self.content_history = []
        self.content_history.append({
            "src": src,
            "dest": dest,
            "content": content
        })
        return self.content_history
    
    def confirm_done(self) -> bool:
        """ Remove the done message and return True if present else false"""
        if len(self.content_history) > 0:
            last_content = self.content_history[-1].get('content')
            if isinstance(last_content, str) and "DONE" == last_content.upper().strip():
                self.content_history.pop()
                return True
        return False