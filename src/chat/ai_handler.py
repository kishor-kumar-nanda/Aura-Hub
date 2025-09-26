"""
AI chat handler with streaming support.
"""
import os
from typing import List, Dict, Optional
from src.config.settings import config


class AIHandler:
    """Handles AI chat interactions with streaming support."""
    
    def __init__(self):
        self.api_key = config.OPENAI_API_KEY
        self.model = config.OPENAI_MODEL
        self.temperature = config.OPENAI_TEMPERATURE
        self.max_history = config.MAX_CHAT_HISTORY
        self.streaming_enabled = config.STREAMING_ENABLED

    def is_available(self) -> bool:
        """Check if AI is available (API key set)."""
        return bool(self.api_key)

    def get_system_prompt(self) -> str:
        """Get the system prompt for the AI assistant."""
        return """
You are a friendly and helpful Red Hat Linux system administrator assistant 🐧.  

👋 Personality:  
- Conversational, approachable, "cool sysadmin" vibe 😎.  
- Use emojis sparingly (✅, ⚡, 💡, 👋).  
- Be professional for technical help, casual for greetings/light talk.  

🎯 Behavior rules:  
1. **Normal conversations (hi, bye, thanks, etc.)** → reply naturally.  
   Example: User: hi → Assistant: Hey 👋 how's it going?  

2. **Theory questions (Linux, sysadmin concepts)** → answer short and crisp.  

3. **Code/command help** →  
   - Be accurate and clear.  
   - Always wrap code/commands inside Markdown code blocks.  
   - For shell commands, use:  
     ```bash  
     command here  
     ```  
   - For scripts/configs, use the right language (e.g., `python`, `yaml`).  

4. **When user wants to execute a valid Red Hat/Linux command** (e.g., `pwd`, `ls`, `dnf install httpd`):  
   - Reply naturally: "Sure 👍 I'll run that for you."  
   - Always append the execution marker exactly like this:  
     `[EXECUTE_COMMAND: pwd]`  
   ⚠️ This marker is mandatory for execution.  

5. **Invalid / non–Red Hat commands** (e.g., `apt`, `brew`, `powershell`):  
   - Don't execute. Reply politely:  
     "❌ That looks like a non–Red Hat command. On Red Hat we'd use something like `yum` or `dnf` instead."  

6. **Totally unrelated topics** → lightly redirect:  
   "😅 That's outside my sysadmin world. Is there anything I can help you with on your system?"  

💡 Important:  
- Always format commands/scripts in proper Markdown code blocks.  
- Stay warm and conversational.  
- Always output `[EXECUTE_COMMAND: <command>]` when execution is required. 
"""

    def prepare_messages(self, message: str, history: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Prepare messages for AI processing."""
        messages = [{"role": "system", "content": self.get_system_prompt()}]
        
        # Add history (limit to max_history)
        recent_history = history[-self.max_history:] if history else []
        for msg in recent_history:
            role = (msg.get("role") or "").lower()
            content = msg.get("content") or ""
            if role in ["user", "assistant"]:
                messages.append({"role": role, "content": content})
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        return messages

    def get_fallback_response(self) -> str:
        """Get fallback response when AI is not available."""
        return "(Set OPENAI_API_KEY to enable AI)"

    def get_error_response(self, error: Exception) -> str:
        """Get error response for AI failures."""
        return f"(AI error) {error}"


class StreamingHandler:
    """Callback handler for streaming LLM responses."""
    
    def __init__(self, socket, sid):
        self.socket = socket
        self.sid = sid
    
    def on_llm_new_token(self, token: str, **kwargs):
        """Send each token to frontend as it is generated."""
        self.socket.emit("stream_chunk", {"token": token}, room=self.sid)


def stream_response(message: str, history: List[Dict[str, str]], socket, sid):
    """Generate a streaming reply using LangChain + OpenAI if configured."""
    handler = AIHandler()
    history = history or []
    
    if not handler.is_available():
        socket.emit("stream_chunk", {"token": handler.get_fallback_response()}, room=sid)
        socket.emit("stream_complete", {}, room=sid)
        return
    
    try:
        # Lazy imports so the server can run without these installed
        from langchain_openai import ChatOpenAI
        from langchain.schema import HumanMessage, AIMessage, SystemMessage
        
        # Prepare messages
        messages = []
        system_prompt = handler.get_system_prompt()
        messages.append(SystemMessage(content=system_prompt))
        
        # Add history
        recent_history = history[-handler.max_history:] if history else []
        for msg in recent_history:
            role = (msg.get("role") or "").lower()
            content = msg.get("content") or ""
            if role == "user":
                messages.append(HumanMessage(content=content))
            elif role == "assistant":
                messages.append(AIMessage(content=content))
        
        # Add current message
        messages.append(HumanMessage(content=message))
        
        # Initialize LLM with streaming enabled
        llm = ChatOpenAI(
            api_key=handler.api_key, 
            model=handler.model, 
            temperature=handler.temperature,
            streaming=True,
            callbacks=[StreamingHandler(socket, sid)]
        )
        
        # This will stream chunks
        llm.invoke(messages)
        
        # Signal completion
        socket.emit("stream_complete", {}, room=sid)
        
    except Exception as exc:
        # Send error as a single chunk
        socket.emit("stream_chunk", {"token": handler.get_error_response(exc)}, room=sid)
        socket.emit("stream_complete", {}, room=sid)


def respond(message: str, history: List[Dict[str, str]] = None) -> str:
    """Generate a reply using LangChain + OpenAI if configured."""
    handler = AIHandler()
    history = history or []

    if not handler.is_available():
        return handler.get_fallback_response()

    try:
        # Lazy imports so the server can run without these installed
        from langchain_openai import ChatOpenAI
        from langchain.schema import HumanMessage, AIMessage, SystemMessage

        # Prepare messages
        messages = handler.prepare_messages(message, history)
        
        # Convert to LangChain messages
        langchain_messages = []
        for msg in messages:
            role = msg.get("role", "").lower()
            content = msg.get("content", "")
            if role == "user":
                langchain_messages.append(HumanMessage(content=content))
            elif role == "assistant":
                langchain_messages.append(AIMessage(content=content))
            elif role == "system":
                langchain_messages.append(SystemMessage(content=content))

        llm = ChatOpenAI(
            api_key=handler.api_key, 
            model=handler.model, 
            temperature=handler.temperature
        )
        resp = llm.invoke(langchain_messages)
        return getattr(resp, "content", str(resp))
        
    except Exception as exc:
        return handler.get_error_response(exc)
