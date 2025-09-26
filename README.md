# 🚀 Terminal + Chat Application

A sophisticated web application that combines a **real-time terminal emulator** with an **AI-powered chat assistant** specifically designed for **Red Hat Linux system administration**.

## ✨ Features

- **🖥️ Real Terminal Emulation**: Full xterm.js integration with PTY support
- **🤖 AI-Powered Assistant**: LangChain + OpenAI integration with streaming responses
- **🔒 Security-First Design**: Command validation and sandboxing
- **📱 Responsive UI**: Drag-to-resize panels with modern Bootstrap design
- **⚡ Real-time Communication**: WebSocket-based terminal and chat
- **🎯 Red Hat Specialized**: Optimized for Red Hat Linux administration

## 🏗️ Architecture

### Modular Structure
```
src/
├── config/          # Configuration management
├── terminal/        # Terminal emulation and command handling
├── chat/           # AI chat functionality
├── utils/          # Utility functions
└── app.py          # Main Flask application

static/
├── css/            # Stylesheets
└── js/             # Frontend JavaScript

templates/
└── index.html      # Main HTML template
```

### Key Components

- **PTY Manager**: Handles pseudo-terminal processes
- **Command Validator**: Security and validation for terminal commands
- **AI Handler**: LangChain integration with streaming support
- **Python Executor**: Safe Python code execution
- **Configuration**: Environment-based settings management

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.8+
- Red Hat Linux system (or compatible)
- OpenAI API key (optional, for AI features)

### 2. Installation

```bash
# Clone the repository
git clone <repository-url>
cd hackathon_projects

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit configuration
nano .env
```

Set your OpenAI API key:
```bash
export OPENAI_API_KEY=sk-your-api-key-here
```

### 4. Run the Application

```bash
# Using the new modular entry point
python main.py

# Or using the legacy entry point
python app.py
```

### 5. Access the Application

Open your browser and navigate to: `http://127.0.0.1:5002`

## 🎯 Usage

### Terminal Panel
- **Left panel**: Real bash terminal with full PTY support
- **Commands**: All standard Red Hat Linux commands
- **Security**: Only whitelisted commands are allowed
- **Persistence**: Working directory persists across sessions

### Chat Panel
- **Right panel**: AI-powered chat assistant
- **Natural Language**: Ask questions in plain English
- **Command Execution**: AI can execute terminal commands
- **Streaming**: Real-time response streaming
- **History**: Conversation history maintained per session

### Example Interactions

```
User: "Show me running processes"
AI: "Sure 👍 I'll run that for you."
[Executes: ps aux]

User: "How do I check disk usage?"
AI: "You can use the `df` command to check disk usage:
     ```bash
     df -h
     ```
     Would you like me to run it for you?"
```

## 🔧 Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `development` | Flask environment |
| `FLASK_DEBUG` | `True` | Debug mode |
| `FLASK_SECRET_KEY` | `dev-secret-key-change-me` | Flask secret key |
| `FLASK_HOST` | `127.0.0.1` | Host to bind to |
| `FLASK_PORT` | `5002` | Port to bind to |
| `OPENAI_API_KEY` | - | OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model |
| `DEFAULT_SHELL` | `/bin/bash` | Default shell |
| `MAX_CHAT_HISTORY` | `50` | Max chat history length |

### Security Settings

The application includes comprehensive security measures:

- **Command Whitelist**: Only allowed Red Hat commands can be executed
- **Pattern Detection**: Dangerous command patterns are blocked
- **Sandboxed Execution**: Commands run in controlled environment
- **Session Isolation**: Each client has independent terminal session

## 🛠️ Development

### Project Structure

```
hackathon_projects/
├── src/                    # Source code
│   ├── config/            # Configuration
│   ├── terminal/          # Terminal management
│   ├── chat/              # AI chat
│   ├── utils/             # Utilities
│   └── app.py             # Main application
├── static/                # Static assets
├── templates/             # HTML templates
├── tests/                 # Test files
├── docs/                  # Documentation
├── main.py                # Entry point
├── app.py                 # Legacy entry point
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
└── README.md             # This file
```

### Adding New Features

1. **New Terminal Commands**: Update `src/terminal/command_validator.py`
2. **AI Behavior**: Modify `src/chat/ai_handler.py`
3. **Configuration**: Add to `src/config/settings.py`
4. **UI Changes**: Update `static/` and `templates/`

### Testing

```bash
# Run tests (when implemented)
pytest tests/

# Lint code
flake8 src/

# Format code
black src/
```

## 🔒 Security Considerations

⚠️ **Important**: This application executes real shell commands on the server. Use only in trusted environments:

- Never expose publicly without proper authentication
- Consider additional sandboxing for production use
- Regularly review and update command whitelist
- Monitor command execution logs

## 🚀 Deployment

### Production Checklist

- [ ] Set `FLASK_ENV=production`
- [ ] Use strong `FLASK_SECRET_KEY`
- [ ] Configure proper authentication
- [ ] Set up reverse proxy (nginx)
- [ ] Enable HTTPS
- [ ] Configure logging
- [ ] Set up monitoring

### Docker Deployment (Future)

```dockerfile
# Example Dockerfile (to be implemented)
FROM python:3.9-slim
# ... implementation details
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **xterm.js** for terminal emulation
- **LangChain** for AI integration
- **Flask-SocketIO** for real-time communication
- **Bootstrap** for UI components

---

**Built with ❤️ for the hackathon community**