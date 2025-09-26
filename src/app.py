"""
Main Flask application with modular architecture.
"""
import os
import subprocess
import re
from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO, emit, disconnect

from src.config.settings import config
from src.terminal.pty_manager import pty_manager
from src.terminal.command_validator import command_validator
from src.terminal.python_executor import python_executor
from src.chat.ai_handler import respond, stream_response


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__, static_folder="../static", template_folder="../templates")
    app.secret_key = config.SECRET_KEY
    
    # Initialize SocketIO
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")
    
    # Register routes
    register_routes(app)
    register_socketio_handlers(app, socketio)
    
    return app, socketio


def register_routes(app):
    """Register Flask routes."""
    
    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/terminal", methods=["POST"])
    def terminal():
        data = request.get_json(silent=True) or {}
        command = (data.get("command") or "").strip()

        if not command:
            return jsonify({"output": ""})

        # Handle built-in 'cd' so directory persists across commands
        if command == "cd" or command.startswith("cd "):
            try:
                parts = command.split(maxsplit=1)
                target = os.path.expanduser(parts[1]) if len(parts) > 1 else os.path.expanduser("~")
                new_dir = _set_persistent_cwd(os.path.join(_get_persistent_cwd(), target) if not os.path.isabs(target) else target)
                return jsonify({"output": new_dir})
            except Exception as exc:
                return jsonify({"output": f"cd: {exc}"})

        # Execute using bash with the session's current working directory
        try:
            result = subprocess.run(
                command,
                shell=True,
                executable=config.DEFAULT_SHELL,
                cwd=_get_persistent_cwd(),
                capture_output=True,
                text=True,
            )
            stdout = result.stdout or ""
            stderr = result.stderr or ""
            if result.returncode != 0 and not stdout:
                return jsonify({"output": stderr.strip() or f"Process exited with {result.returncode}"})
            return jsonify({"output": (stdout + ("\n" + stderr if stderr else "")).strip()})
        except FileNotFoundError:
            return jsonify({"output": f"Error: {config.DEFAULT_SHELL} not found on server."})
        except Exception as exc:
            return jsonify({"output": f"Error: {exc}"})

    @app.route("/chat", methods=["POST"])
    def chat():
        data = request.get_json(silent=True) or {}
        message = (data.get("message") or "").strip()

        if not message:
            return jsonify({"response": "Please enter a message."})

        # Maintain a simple per-session conversation history
        history = session.get("chat_history", [])
        history.append({"role": "user", "content": message})

        reply = respond(message, history)

        # Check if the AI response contains a command execution request
        command_match = re.search(r'\[EXECUTE_COMMAND:\s*([^\]]+)\]', reply)
        if command_match:
            command = command_match.group(1).strip()
            # Store the command for the frontend to execute
            session["pending_command"] = command
            # Remove the marker from the response
            reply = re.sub(r'\[EXECUTE_COMMAND:\s*[^\]]+\]', '', reply).strip()

        history.append({"role": "assistant", "content": reply})
        session["chat_history"] = history

        response_data = {"response": reply, "history": history}
        if command_match:
            response_data["execute_command"] = command

        return jsonify(response_data)


def register_socketio_handlers(app, socketio):
    """Register SocketIO event handlers."""
    
    @socketio.on("connect")
    def ws_connect():
        # Start a PTY for this client
        sid = request.sid
        proc = pty_manager.create_client(sid, cwd=_get_persistent_cwd())

        def send_output(chunk: str):
            socketio.emit("output", {"data": chunk}, room=sid)

        import threading
        t = threading.Thread(target=proc.read_loop, args=(send_output,), daemon=True)
        t.start()
        emit("output", {"data": "Welcome to xterm.js bash shell\r\n"})

    @socketio.on("input")
    def ws_input(data):
        sid = request.sid
        text = data.get("data", "") if isinstance(data, dict) else ""
        pty_manager.write_to_client(sid, text)

    @socketio.on("resize")
    def ws_resize(data):
        sid = request.sid
        cols = int(data.get("cols", config.DEFAULT_TERMINAL_COLS)) if isinstance(data, dict) else config.DEFAULT_TERMINAL_COLS
        rows = int(data.get("rows", config.DEFAULT_TERMINAL_ROWS)) if isinstance(data, dict) else config.DEFAULT_TERMINAL_ROWS
        pty_manager.resize_client(sid, cols, rows)

    @socketio.on("disconnect")
    def ws_disconnect():
        sid = request.sid
        pty_manager.remove_client(sid)

    @socketio.on("execute_command")
    def ws_execute_command(data):
        """Execute a command in the terminal for the current client."""
        sid = request.sid
        command = data.get("command", "") if isinstance(data, dict) else ""
        
        if not command:
            print("No command provided")
            return
        
        # Validate command
        is_allowed, reason = command_validator.is_command_allowed(command)
        if not is_allowed:
            print(f"Command not allowed: {command} - {reason}")
            socketio.emit("output", {"data": f"❌ Command not allowed: {command} - {reason}\r\n"}, room=sid)
            return
        
        # Sanitize command
        sanitized_command = command_validator.sanitize_command(command)
        
        # Send the command to the terminal followed by Enter
        pty_manager.write_to_client(sid, sanitized_command + "\r")

    @socketio.on("chat_message")
    def handle_chat_message(data):
        """Handle streaming chat messages via Socket.IO."""
        message = data.get("message", "").strip()
        if not message:
            return
        
        # Get session ID for this connection
        sid = request.sid
        
        # Maintain conversation history
        history = session.get("chat_history", [])
        history.append({"role": "user", "content": message})
        session["chat_history"] = history
        
        # Start streaming response
        stream_response(message, history, socketio, sid)


def _get_persistent_cwd() -> str:
    """Get or initialize a per-session current working directory."""
    cwd = session.get("cwd")
    if not cwd:
        cwd = os.path.abspath(os.getcwd())
        session["cwd"] = cwd
    return cwd


def _set_persistent_cwd(new_cwd: str) -> str:
    """Set the persistent current working directory."""
    new_cwd_abs = os.path.abspath(new_cwd)
    if os.path.isdir(new_cwd_abs):
        session["cwd"] = new_cwd_abs
        return new_cwd_abs
    raise FileNotFoundError(f"No such directory: {new_cwd}")


def main():
    """Main entry point for the application."""
    app, socketio = create_app()
    
    # Cleanup on shutdown
    import atexit
    atexit.register(pty_manager.cleanup_all)
    
    # Run the development server with Socket.IO
    socketio.run(app, host=config.HOST, port=config.PORT, debug=config.DEBUG, allow_unsafe_werkzeug=True)


if __name__ == "__main__":
    main()
