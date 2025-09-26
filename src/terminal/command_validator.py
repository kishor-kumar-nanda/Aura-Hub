"""
Command validation and security for terminal operations.
"""
import re
from typing import List, Tuple, Optional
from src.config.settings import config


class CommandValidator:
    """Validates and sanitizes terminal commands."""
    
    def __init__(self):
        self.allowed_commands = set(config.ALLOWED_COMMANDS)
        self.dangerous_patterns = [
            r'rm\s+-rf\s+/',  # Dangerous rm commands
            r':\(\)\s*\{\s*:\s*\|:\s*&\s*\}',  # Fork bomb
            r'wget\s+.*\s+\|.*sh',  # Download and execute
            r'curl\s+.*\s+\|.*sh',  # Download and execute
            r'>\s*/dev/sd[a-z]',  # Writing to disk devices
            r'dd\s+.*of=/dev/',  # Direct disk writing
            r'mkfs\.',  # Filesystem creation
            r'fdisk',  # Disk partitioning
            r'parted',  # Disk partitioning
        ]
        self.compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.dangerous_patterns]

    def is_command_allowed(self, command: str) -> Tuple[bool, str]:
        """
        Check if a command is allowed.
        
        Returns:
            Tuple of (is_allowed, reason)
        """
        if not command or not command.strip():
            return False, "Empty command"
        
        # Extract the base command (first word)
        parts = command.strip().split()
        if not parts:
            return False, "No command provided"
        
        base_command = parts[0]
        
        # Check if base command is in allowed list
        if base_command not in self.allowed_commands:
            return False, f"Command '{base_command}' not in allowed list"
        
        # Check for dangerous patterns
        for pattern in self.compiled_patterns:
            if pattern.search(command):
                return False, f"Dangerous pattern detected: {pattern.pattern}"
        
        # Additional safety checks
        if self._has_dangerous_redirections(command):
            return False, "Dangerous redirections detected"
        
        if self._has_suspicious_pipes(command):
            return False, "Suspicious pipe operations detected"
        
        return True, "Command allowed"

    def _has_dangerous_redirections(self, command: str) -> bool:
        """Check for dangerous redirection patterns."""
        dangerous_redirs = [
            r'>\s*/dev/sd[a-z]',  # Writing to disk devices
            r'>\s*/dev/mem',  # Writing to memory
            r'>\s*/dev/kmem',  # Writing to kernel memory
            r'>\s*/proc/',  # Writing to proc filesystem
            r'>\s*/sys/',  # Writing to sys filesystem
        ]
        
        for pattern in dangerous_redirs:
            if re.search(pattern, command, re.IGNORECASE):
                return True
        return False

    def _has_suspicious_pipes(self, command: str) -> bool:
        """Check for suspicious pipe operations."""
        suspicious_pipes = [
            r'\|\s*sh\s*$',  # Piping to shell
            r'\|\s*bash\s*$',  # Piping to bash
            r'\|\s*eval\s*$',  # Piping to eval
            r'\|\s*exec\s*$',  # Piping to exec
        ]
        
        for pattern in suspicious_pipes:
            if re.search(pattern, command, re.IGNORECASE):
                return True
        return False

    def sanitize_command(self, command: str) -> str:
        """
        Sanitize a command by removing potentially dangerous characters.
        
        Note: This is a basic sanitization. The main security comes from
        the whitelist approach in is_command_allowed().
        """
        # Remove null bytes and control characters
        sanitized = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', command)
        
        # Remove multiple spaces
        sanitized = re.sub(r'\s+', ' ', sanitized)
        
        return sanitized.strip()

    def get_command_help(self, command: str) -> Optional[str]:
        """Get help information for a command."""
        help_info = {
            'ls': 'List directory contents',
            'cd': 'Change directory',
            'pwd': 'Print working directory',
            'cat': 'Display file contents',
            'echo': 'Display text',
            'ps': 'Show running processes',
            'top': 'Display running processes',
            'df': 'Show disk space usage',
            'du': 'Show directory space usage',
            'free': 'Show memory usage',
            'grep': 'Search text patterns',
            'find': 'Search for files',
            'chmod': 'Change file permissions',
            'chown': 'Change file ownership',
            'systemctl': 'Control systemd services',
            'firewall-cmd': 'Manage firewall rules',
            'yum': 'Package manager (older)',
            'dnf': 'Package manager (newer)',
        }
        
        base_command = command.strip().split()[0] if command.strip() else ''
        return help_info.get(base_command)


# Global command validator instance
command_validator = CommandValidator()
