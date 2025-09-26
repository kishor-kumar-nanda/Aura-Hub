"""
PTY (Pseudo-Terminal) management for terminal emulation.
"""
import os
import pty
import select
import fcntl
import termios
import struct
import threading
from typing import Dict, Optional, Callable
from src.config.settings import config


class PtyProcess:
    """Manages a PTY process for terminal emulation."""
    
    def __init__(self, shell: str = None, cwd: str = None, cols: int = None, rows: int = None):
        self.shell = shell or config.DEFAULT_SHELL
        self.cwd = cwd or os.getcwd()
        self.cols = cols or config.DEFAULT_TERMINAL_COLS
        self.rows = rows or config.DEFAULT_TERMINAL_ROWS
        self.pid = None
        self.fd = None
        self.read_thread = None
        self.alive = False

    def spawn(self):
        """Spawn a new PTY process."""
        pid, fd = pty.fork()
        if pid == 0:
            # Child: exec shell
            try:
                os.chdir(self.cwd)
            except Exception:
                pass
            os.execv(self.shell, [self.shell, "-l"])
        else:
            self.pid = pid
            self.fd = fd
            self._set_winsize(self.rows, self.cols)
            self.alive = True

    def _set_winsize(self, rows: int, cols: int):
        """Set terminal window size."""
        if self.fd is None:
            return
        # TIOCSWINSZ
        winsize = struct.pack("HHHH", rows, cols, 0, 0)
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, winsize)

    def write(self, data: str):
        """Write data to the PTY."""
        if self.fd is None:
            return
        os.write(self.fd, data.encode())

    def read_loop(self, on_output: Callable[[str], None]):
        """Read loop for PTY output."""
        if self.fd is None:
            return
        try:
            while self.alive:
                r, _, _ = select.select([self.fd], [], [], 0.1)
                if self.fd in r:
                    try:
                        data = os.read(self.fd, 1024)
                        if not data:
                            break
                        on_output(data.decode(errors="ignore"))
                    except OSError:
                        break
        finally:
            self.alive = False

    def resize(self, cols: int, rows: int):
        """Resize the terminal."""
        self.cols = cols
        self.rows = rows
        self._set_winsize(rows, cols)

    def terminate(self):
        """Terminate the PTY process."""
        self.alive = False
        try:
            if self.pid:
                try:
                    os.kill(self.pid, 15)
                except Exception:
                    pass
            if self.fd is not None:
                try:
                    os.close(self.fd)
                except Exception:
                    pass
        finally:
            self.pid = None
            self.fd = None


class PtyManager:
    """Manages multiple PTY processes for different clients."""
    
    def __init__(self):
        self.clients: Dict[str, PtyProcess] = {}

    def create_client(self, client_id: str, cwd: str = None) -> PtyProcess:
        """Create a new PTY process for a client."""
        proc = PtyProcess(cwd=cwd)
        proc.spawn()
        self.clients[client_id] = proc
        return proc

    def get_client(self, client_id: str) -> Optional[PtyProcess]:
        """Get PTY process for a client."""
        return self.clients.get(client_id)

    def remove_client(self, client_id: str):
        """Remove and terminate PTY process for a client."""
        proc = self.clients.pop(client_id, None)
        if proc:
            proc.terminate()

    def write_to_client(self, client_id: str, data: str):
        """Write data to a client's PTY."""
        proc = self.get_client(client_id)
        if proc:
            proc.write(data)

    def resize_client(self, client_id: str, cols: int, rows: int):
        """Resize a client's terminal."""
        proc = self.get_client(client_id)
        if proc:
            proc.resize(cols, rows)

    def cleanup_all(self):
        """Clean up all PTY processes."""
        for client_id in list(self.clients.keys()):
            self.remove_client(client_id)


# Global PTY manager instance
pty_manager = PtyManager()
