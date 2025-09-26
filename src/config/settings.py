"""
Configuration settings for the Terminal + Chat application.
"""
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Base configuration class."""
    
    # Flask settings
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-me")
    HOST = os.environ.get("FLASK_HOST", "127.0.0.1")
    PORT = int(os.environ.get("FLASK_PORT", 5002))
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() == "true"
    
    # OpenAI settings
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    OPENAI_TEMPERATURE = float(os.environ.get("OPENAI_TEMPERATURE", "0.2"))
    
    # Terminal settings
    DEFAULT_SHELL = os.environ.get("DEFAULT_SHELL", "/bin/bash")
    DEFAULT_TERMINAL_ROWS = int(os.environ.get("DEFAULT_TERMINAL_ROWS", "24"))
    DEFAULT_TERMINAL_COLS = int(os.environ.get("DEFAULT_TERMINAL_COLS", "80"))
    
    # Security settings
    ALLOWED_COMMANDS = [
        "yum", "dnf", "rpm", "systemctl", "firewall-cmd",
        "ls", "cd", "pwd", "cat", "echo", "vi", "nano", "bash",
        "chmod", "chown", "ps", "kill", "top", "df", "du", "free",
        "mount", "umount", "ifconfig", "ip", "ping", "curl", "wget",
        "grep", "awk", "sed", "find", "tar", "gzip", "ssh", "scp",
        "rsync", "crontab", "journalctl", "tail", "head", "less",
        "more", "vim", "nano", "chmod", "chown", "chgrp", "ln",
        "cp", "mv", "rm", "mkdir", "rmdir", "touch", "file",
        "which", "whereis", "locate", "updatedb", "history"
    ]
    
    # Python execution settings
    ALLOWED_PYTHON_GLOBALS = {
        "len": len,
        "sum": sum,
        "min": min,
        "max": max,
        "sorted": sorted,
        "range": range,
        "abs": abs,
        "round": round,
    }
    
    # Chat settings
    MAX_CHAT_HISTORY = int(os.environ.get("MAX_CHAT_HISTORY", "50"))
    STREAMING_ENABLED = os.environ.get("STREAMING_ENABLED", "True").lower() == "true"
    
    # UI settings
    DEFAULT_TERMINAL_WIDTH = 70  # percentage
    DEFAULT_CHAT_WIDTH = 30      # percentage
    MIN_TERMINAL_WIDTH = 50      # percentage
    MAX_TERMINAL_WIDTH = 90      # percentage
    MIN_CHAT_WIDTH = 10          # percentage
    MAX_CHAT_WIDTH = 50          # percentage


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Testing configuration."""
    DEBUG = True
    TESTING = True
    OPENAI_API_KEY = "test-key"  # Mock key for testing


def get_config(config_name: str = None) -> Config:
    """Get configuration based on environment."""
    config_mapping = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig,
    }
    
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    return config_mapping.get(config_name, DevelopmentConfig)()


# Global config instance
config = get_config()
