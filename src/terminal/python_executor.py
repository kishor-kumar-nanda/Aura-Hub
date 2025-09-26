"""
Safe Python code execution for demo purposes.
"""
import ast
import io
import contextlib
from typing import Dict, Any
from src.config.settings import config


class PythonExecutor:
    """Safely executes Python code with limited global namespace."""
    
    def __init__(self):
        self.allowed_globals = config.ALLOWED_PYTHON_GLOBALS.copy()
        self.global_state = {}  # Shared state across executions

    def execute(self, code: str) -> str:
        """
        Execute Python code safely with limited global namespace.
        
        Args:
            code: Python code to execute
            
        Returns:
            Output string or error message
        """
        if not code or not code.strip():
            return ""
        
        # Create safe globals with shared state
        safe_globals = {
            **self.allowed_globals,
            **self.global_state,
            "__builtins__": {}
        }
        
        stdout_buffer = io.StringIO()
        
        try:
            # Try exec first (handles statements). Capture print output.
            with contextlib.redirect_stdout(stdout_buffer):
                compiled_exec = compile(ast.parse(code, mode="exec"), "<repl>", "exec")
                exec(compiled_exec, safe_globals, safe_globals)
            
            # Update global state with any new variables
            self.global_state.update({
                k: v for k, v in safe_globals.items() 
                if not k.startswith('_') and k not in self.allowed_globals
            })
            
            # If nothing was printed, try evaluating as expression to show a value.
            output = stdout_buffer.getvalue()
            if not output.strip():
                try:
                    value = eval(
                        compile(ast.parse(code, mode="eval"), "<repl>", "eval"), 
                        safe_globals, 
                        safe_globals
                    )
                    if value is not None:
                        return str(value)
                except Exception:
                    pass
            
            return output.strip() or "OK"
            
        except SyntaxError as exc:
            return f"Syntax Error: {exc}"
        except Exception as exc:
            return f"Error: {exc}"

    def reset_state(self):
        """Reset the global state."""
        self.global_state.clear()

    def get_state(self) -> Dict[str, Any]:
        """Get current global state."""
        return self.global_state.copy()

    def set_variable(self, name: str, value: Any):
        """Set a variable in the global state."""
        self.global_state[name] = value

    def get_variable(self, name: str) -> Any:
        """Get a variable from the global state."""
        return self.global_state.get(name)


# Global Python executor instance
python_executor = PythonExecutor()
