"""
Basic tests for the modular application structure.
"""
import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.config.settings import Config, get_config
from src.terminal.command_validator import CommandValidator
from src.terminal.python_executor import PythonExecutor
from src.chat.ai_handler import AIHandler


class TestConfig(unittest.TestCase):
    """Test configuration management."""
    
    def test_config_creation(self):
        """Test that config can be created."""
        config = Config()
        self.assertIsNotNone(config)
        self.assertIsInstance(config.ALLOWED_COMMANDS, list)
        self.assertGreater(len(config.ALLOWED_COMMANDS), 0)
    
    def test_get_config(self):
        """Test config retrieval."""
        config = get_config('testing')
        self.assertIsNotNone(config)
        self.assertTrue(config.TESTING)


class TestCommandValidator(unittest.TestCase):
    """Test command validation."""
    
    def setUp(self):
        self.validator = CommandValidator()
    
    def test_allowed_command(self):
        """Test that allowed commands pass validation."""
        is_allowed, reason = self.validator.is_command_allowed("ls -la")
        self.assertTrue(is_allowed)
        self.assertEqual(reason, "Command allowed")
    
    def test_disallowed_command(self):
        """Test that disallowed commands fail validation."""
        is_allowed, reason = self.validator.is_command_allowed("apt update")
        self.assertFalse(is_allowed)
        self.assertIn("not in allowed list", reason)
    
    def test_dangerous_command(self):
        """Test that dangerous commands are blocked."""
        is_allowed, reason = self.validator.is_command_allowed("rm -rf /")
        self.assertFalse(is_allowed)
        self.assertIn("Dangerous pattern", reason)


class TestPythonExecutor(unittest.TestCase):
    """Test Python code execution."""
    
    def setUp(self):
        self.executor = PythonExecutor()
    
    def test_simple_expression(self):
        """Test simple expression evaluation."""
        result = self.executor.execute("2 + 2")
        self.assertEqual(result, "4")
    
    def test_print_statement(self):
        """Test print statement execution."""
        result = self.executor.execute("print('Hello, World!')")
        self.assertEqual(result, "Hello, World!")
    
    def test_variable_assignment(self):
        """Test variable assignment and retrieval."""
        self.executor.execute("x = 42")
        result = self.executor.execute("x")
        self.assertEqual(result, "42")
    
    def test_error_handling(self):
        """Test error handling."""
        result = self.executor.execute("1 / 0")
        self.assertIn("Error", result)


class TestAIHandler(unittest.TestCase):
    """Test AI handler functionality."""
    
    def setUp(self):
        self.handler = AIHandler()
    
    def test_system_prompt(self):
        """Test system prompt generation."""
        prompt = self.handler.get_system_prompt()
        self.assertIsInstance(prompt, str)
        self.assertIn("Red Hat Linux", prompt)
    
    def test_message_preparation(self):
        """Test message preparation."""
        messages = self.handler.prepare_messages("test", [])
        self.assertIsInstance(messages, list)
        self.assertGreater(len(messages), 0)
        self.assertEqual(messages[-1]["role"], "user")
        self.assertEqual(messages[-1]["content"], "test")
    
    @patch.dict(os.environ, {'OPENAI_API_KEY': ''})
    def test_no_api_key(self):
        """Test behavior when no API key is set."""
        handler = AIHandler()
        self.assertFalse(handler.is_available())


if __name__ == '__main__':
    # Run tests
    unittest.main(verbosity=2)
