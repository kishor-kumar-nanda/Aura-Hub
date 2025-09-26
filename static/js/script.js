document.addEventListener("DOMContentLoaded", () => {
  // Global socket variable for command execution
  let socket = null;
  let term = null;

  // Streaming variables
  let currentStreamBubble = null;
  let currentStreamText = "";
  let typingIndicator = null;
  
  // Initialize dynamic resizing
  initializeResizablePanels();
  
  // Initialize socket
  try {
    socket = window.io ? window.io() : null;
    console.log("Socket initialized:", !!socket);
    console.log("Window.io available:", !!window.io);
    if (socket) {
      console.log("Socket object:", socket);
      
      // Add connection event listeners for debugging
      socket.on('connect', () => {
        console.log('✅ Socket connected successfully');
      });
      
      socket.on('connect_error', (error) => {
        console.error('❌ Socket connection error:', error);
      });
      
      socket.on('disconnect', (reason) => {
        console.log('⚠️ Socket disconnected:', reason);
      });
    }
  } catch (error) {
    console.error("Socket initialization error:", error);
  }
  
  // Fallback: Initialize terminal even without socket for basic functionality
  if (!socket) {
    console.log("⚠️ Socket not available, initializing terminal in fallback mode");
  }
  
  // Xterm.js setup
  const xtermContainer = document.getElementById("xterm-container");
  console.log("Xterm container found:", !!xtermContainer);
  console.log("Terminal class available:", !!window.Terminal);
  console.log("FitAddon available:", !!window.FitAddon);
  
  if (xtermContainer && window.Terminal) {
    console.log("✅ Initializing terminal...");
    console.log("Container dimensions:", xtermContainer.offsetWidth, "x", xtermContainer.offsetHeight);
    
    term = new window.Terminal({
      cursorBlink: true,
      fontSize: 14,
      theme: { background: "#0d0d0d" },
      rows: 24,
      cols: 80
    });
    const fitAddon = new window.FitAddon.FitAddon();
    term.loadAddon(fitAddon);
    term.open(xtermContainer);
    
    // Force fit after a short delay to ensure container is rendered
    setTimeout(() => {
      console.log("Fitting terminal to container...");
      fitAddon.fit();
      console.log("Terminal dimensions after fit:", term.cols, "x", term.rows);
    }, 100);
    
    console.log("✅ Terminal initialized successfully");
    
    // Make fitAddon globally accessible for resizing
    window.fitAddon = fitAddon;

    // Initialize terminal with welcome message
    console.log("Writing welcome message to terminal...");
    term.write("Welcome to the Terminal Demo!\r\n");
    term.write("Type 'help' for available commands or use the chat panel.\r\n\r\n");
    term.write("$ ");
    console.log("Terminal welcome message written");

    if (socket) {
      socket.on("connect", () => {
        console.log("Socket connected:", socket.id);
        // Resize PTY to match terminal cols/rows
        const { cols, rows } = term;
        socket.emit("resize", { cols, rows });
      });

      socket.on("output", (msg) => {
        if (msg && typeof msg.data === "string") {
          term.write(msg.data);
          // Auto-scroll terminal to bottom
          term.scrollToBottom();
        }
      });

      term.onData((data) => {
        socket.emit("input", { data });
      });

      window.addEventListener("resize", () => {
        // Small delay to ensure layout has updated
        setTimeout(() => {
          fitAddon.fit();
          const { cols, rows } = term;
          socket.emit("resize", { cols, rows });
        }, 100);
      });
    } else {
      // Fallback mode: Handle terminal input locally
      term.onData((data) => {
        // Handle basic terminal commands
        if (data === '\r') { // Enter key
          term.write('\r\n');
          // Get current line and process it
          const currentLine = term.buffer.active.getLine(term.buffer.active.cursorY).translateToString().trim();
          if (currentLine) {
            processTerminalCommand(currentLine);
          }
          term.write('$ ');
        } else if (data === '\x7f') { // Backspace
          term.write('\b \b');
        } else {
          term.write(data);
        }
      });
    }
    
    // Streaming event handlers (only if socket is available)
    if (socket) {
      socket.on("stream_chunk", (msg) => {
        if (!currentStreamBubble) {
          // Create new streaming bubble
          currentStreamBubble = document.createElement("div");
          currentStreamBubble.className = "chat-item d-flex flex-column";
          
          const bubble = document.createElement("div");
          bubble.className = "chat-bubble system";
          currentStreamBubble.appendChild(bubble);
          
          chatMessages.appendChild(currentStreamBubble);
          currentStreamText = "";
        }
        
        // Add token to current text
        currentStreamText += msg.token;
        
        // Update bubble content with markdown rendering
        const bubble = currentStreamBubble.querySelector(".chat-bubble");
        bubble.innerHTML = renderMarkdown(currentStreamText);
        
        // Auto-scroll to bottom
        chatMessages.scrollTo({
          top: chatMessages.scrollHeight,
          behavior: "smooth"
        });
      });
      
      socket.on("stream_complete", () => {
        // Check for command execution in the completed stream
        if (currentStreamText) {
          const commandMatch = currentStreamText.match(/\[EXECUTE_COMMAND:\s*([^\]]+)\]/);
          if (commandMatch) {
            const command = commandMatch[1].trim();
            console.log("Command detected in stream:", command);
            
            // Add a visual indicator that command is being executed
            const execIndicator = document.createElement("div");
            execIndicator.className = "chat-item d-flex flex-column";
            execIndicator.innerHTML = `
              <div class="chat-bubble system" style="background-color: #2d4a2d; border-left: 3px solid #28a745;">
                <i class="bi bi-terminal me-2"></i>Executing: <code class="inline-code">${command}</code>
              </div>
            `;
            chatMessages.appendChild(execIndicator);
            
            // Execute the command in the terminal
            if (socket) {
              console.log("✅ Sending command:", command);
              socket.emit("execute_command", { command: command });
            }
            
            // Remove the command marker from the displayed text
            const bubble = currentStreamBubble?.querySelector(".chat-bubble");
            if (bubble) {
              bubble.innerHTML = renderMarkdown(currentStreamText.replace(/\[EXECUTE_COMMAND:\s*[^\]]+\]/g, '').trim());
            }
          }
        }
        
        // Add actions to the completed stream bubble
        if (currentStreamBubble) {
          const actions = document.createElement("div");
          actions.className = "chat-actions d-flex align-items-center mt-1";
          actions.innerHTML = `
            <i class="bi bi-clipboard chat-action-btn" title="Copy"></i>
            <i class="bi bi-arrow-repeat chat-action-btn" title="Retry"></i>
          `;
          
          actions.querySelector('.bi-clipboard')?.addEventListener('click', async () => {
            try { await navigator.clipboard.writeText(currentStreamText); } catch {}
          });
          actions.querySelector('.bi-arrow-repeat')?.addEventListener('click', () => {
            chatInput.value = currentStreamText;
            chatInput.focus();
          });
          
          currentStreamBubble.appendChild(actions);
          
          // Reset streaming state
          currentStreamBubble = null;
          currentStreamText = "";
        }
      });
    }
  } else {
    console.error("❌ Failed to initialize terminal - missing container or Terminal class");
    if (!xtermContainer) {
      console.error("❌ xterm-container element not found");
    }
    if (!window.Terminal) {
      console.error("❌ Terminal class not available");
    }
    if (!window.FitAddon) {
      console.error("❌ FitAddon class not available");
    }
    
    // Fallback: Show a message in the terminal container
    if (xtermContainer) {
      xtermContainer.innerHTML = `
        <div style="padding: 20px; color: #fff; background: #0d0d0d; height: 100%; display: flex; flex-direction: column; justify-content: center; align-items: center;">
          <h3>Terminal Not Available</h3>
          <p>Please check the browser console for errors.</p>
          <p>Make sure JavaScript is enabled and the page loaded completely.</p>
        </div>
      `;
    }
  }

  // Chat elements
  const chatForm = document.getElementById("chat-form");
  const chatInput = document.getElementById("chat-text");
  const chatMessages = document.getElementById("chat-messages");
  
  console.log("Chat elements found:");
  console.log("  chatForm:", !!chatForm);
  console.log("  chatInput:", !!chatInput);
  console.log("  chatMessages:", !!chatMessages);
  
  // Initialize chat with welcome message
  if (chatMessages) {
    appendChatBubble("Hello! I'm your AI assistant. How can I help you today?", "system");
  }

  // Typing indicator functions
  function showTypingIndicator() {
    if (typingIndicator) return;
    
    typingIndicator = document.createElement("div");
    typingIndicator.className = "chat-item d-flex flex-column";
    typingIndicator.innerHTML = `
      <div class="chat-bubble system typing-indicator">
        <div class="typing-dots"><span></span><span></span><span></span></div>
        <span class="typing-text">AI is typing...</span>
      </div>
    `;
    chatMessages.appendChild(typingIndicator);
    chatMessages.scrollTo({ top: chatMessages.scrollHeight, behavior: 'smooth' });
  }

  function hideTypingIndicator() {
    if (typingIndicator) {
      typingIndicator.remove();
      typingIndicator = null;
    }
  }

  // Process terminal commands in fallback mode
  function processTerminalCommand(command) {
    console.log("Processing command:", command);
    
    // Basic command handling
    switch (command.toLowerCase()) {
      case 'help':
        term.write("Available commands:\r\n");
        term.write("  help     - Show this help message\r\n");
        term.write("  clear    - Clear the terminal\r\n");
        term.write("  pwd      - Show current directory\r\n");
        term.write("  ls       - List files\r\n");
        term.write("  echo     - Echo text\r\n");
        term.write("  date     - Show current date\r\n");
        term.write("  whoami   - Show current user\r\n");
        term.write("\r\n");
        break;
      case 'clear':
        term.clear();
        break;
      case 'pwd':
        term.write("/Users/kishorkumarnanda/Documents/cursor_projects/hackathon_projects\r\n");
        break;
      case 'ls':
        term.write("app.py  ai_chat.py  requirements.txt  README.md\r\n");
        term.write("static/  templates/  .env  .venv/\r\n");
        break;
      case 'date':
        term.write(new Date().toString() + "\r\n");
        break;
      case 'whoami':
        term.write("kishorkumarnanda\r\n");
        break;
      default:
        if (command.startsWith('echo ')) {
          term.write(command.substring(5) + "\r\n");
        } else {
          term.write(`Command not found: ${command}\r\n`);
          term.write("Type 'help' for available commands.\r\n");
        }
    }
  }

  // Simple markdown renderer
  function renderMarkdown(text) {
    return text
      // Headers
      .replace(/^### (.*$)/gim, '<h3>$1</h3>')
      .replace(/^## (.*$)/gim, '<h2>$1</h2>')
      .replace(/^# (.*$)/gim, '<h1>$1</h1>')
      // Bold text
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      // Italic text
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      // Code blocks
      .replace(/```bash\n([\s\S]*?)\n```/g, '<pre class="code-block"><code class="language-bash">$1</code></pre>')
      .replace(/```([\s\S]*?)```/g, '<pre class="code-block"><code>$1</code></pre>')
      // Inline code
      .replace(/`([^`]+)`/g, '<code class="inline-code">$1</code>')
      // Line breaks
      .replace(/\n/g, '<br>')
      // Lists
      .replace(/^\d+\.\s+(.*)$/gm, '<li>$1</li>')
      .replace(/(<li>.*<\/li>)/s, '<ol>$1</ol>')
      .replace(/^[-*]\s+(.*)$/gm, '<li>$1</li>')
      .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');
  }

  function appendChatBubble(text, role) {
    const item = document.createElement("div");
    item.className = "chat-item d-flex flex-column";

    const bubble = document.createElement("div");
    bubble.className = `chat-bubble ${role}`;
    
    // Render markdown for system messages, plain text for user messages
    if (role === "system") {
      bubble.innerHTML = renderMarkdown(text);
    } else {
      bubble.textContent = text;
    }

    const actions = document.createElement("div");
    actions.className = "chat-actions d-flex align-items-center mt-1";
    actions.innerHTML = `
      <i class="bi bi-clipboard chat-action-btn" title="Copy"></i>
      <i class="bi bi-arrow-repeat chat-action-btn" title="Retry"></i>
    `;

    actions.querySelector('.bi-clipboard')?.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(text); } catch {}
    });
    actions.querySelector('.bi-arrow-repeat')?.addEventListener('click', () => {
      chatInput.value = text;
      chatInput.focus();
    });

    item.appendChild(bubble);
    item.appendChild(actions);
    chatMessages.appendChild(item);
    // Smooth scroll to bottom
    chatMessages.scrollTo({
      top: chatMessages.scrollHeight,
      behavior: 'smooth'
    });
  }

  chatForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const message = chatInput.value.trim();
    if (!message) return;
    
    // Show user message
    appendChatBubble(message, "user");
    chatInput.value = "";

    // Show typing indicator
    showTypingIndicator();

    // Use Socket.IO for streaming instead of fetch
    if (socket) {
      console.log("Using Socket.IO for streaming...");
      socket.emit("chat_message", { message });
    } else {
      console.log("Socket not available, using fallback...");
      // Fallback to regular chat if socket not available
      try {
        const res = await fetch("/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message })
        });
        const data = await res.json();
        
        // Hide typing indicator
        hideTypingIndicator();
        
        // Show AI response
        appendChatBubble((data.response ?? "(no response)").toString(), "system");
        
        // Check if there's a command to execute
        if (data.execute_command) {
          console.log("Command detected:", data.execute_command);
          
          // Add a visual indicator that command is being executed
          const execIndicator = document.createElement("div");
          execIndicator.className = "chat-item d-flex flex-column";
          execIndicator.innerHTML = `
            <div class="chat-bubble system" style="background-color: #2d4a2d; border-left: 3px solid #28a745;">
              <i class="bi bi-terminal me-2"></i>Executing: <code>${data.execute_command}</code>
            </div>
          `;
          chatMessages.appendChild(execIndicator);
          chatMessages.scrollTo({
            top: chatMessages.scrollHeight,
            behavior: 'smooth'
          });
          
          // Execute the command in the terminal
          if (socket) {
            console.log("✅ Sending command:", data.execute_command);
            socket.emit("execute_command", { command: data.execute_command });
          }
        }
      } catch (err) {
        // Hide typing indicator on error
        hideTypingIndicator();
        appendChatBubble(`Error: ${err}`, "system");
      }
    }
  });
});

// Dynamic Resizable Panels Function
function initializeResizablePanels() {
  const splitter = document.getElementById('splitter');
  const terminalPanel = document.getElementById('terminal-panel');
  const chatPanel = document.getElementById('chat-panel');
  const container = document.querySelector('.resizable-container');
  
  if (!splitter || !terminalPanel || !chatPanel || !container) {
    console.warn('Resizable panels elements not found');
    return;
  }
  
  let isResizing = false;
  let startX = 0;
  let startTerminalWidth = 0;
  let startChatWidth = 0;
  
  // Mouse events for desktop
  splitter.addEventListener('mousedown', (e) => {
    isResizing = true;
    startX = e.clientX;
    startTerminalWidth = terminalPanel.offsetWidth;
    startChatWidth = chatPanel.offsetWidth;
    
    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
    
    e.preventDefault();
  });
  
  function handleMouseMove(e) {
    if (!isResizing) return;
    
    const containerWidth = container.offsetWidth;
    const deltaX = e.clientX - startX;
    const newTerminalWidth = startTerminalWidth + deltaX;
    const newChatWidth = startChatWidth - deltaX;
    
    // Calculate percentages
    const terminalPercent = (newTerminalWidth / containerWidth) * 100;
    const chatPercent = (newChatWidth / containerWidth) * 100;
    
    // Apply constraints (50% min/max for each panel)
    const constrainedTerminalPercent = Math.max(50, Math.min(90, terminalPercent));
    const constrainedChatPercent = Math.max(10, Math.min(50, chatPercent));
    
    // Normalize to ensure they add up to 100%
    const totalPercent = constrainedTerminalPercent + constrainedChatPercent;
    const normalizedTerminalPercent = (constrainedTerminalPercent / totalPercent) * 100;
    const normalizedChatPercent = (constrainedChatPercent / totalPercent) * 100;
    
    terminalPanel.style.width = `${normalizedTerminalPercent}%`;
    chatPanel.style.width = `${normalizedChatPercent}%`;
    
    // Trigger terminal resize if available
    if (window.fitAddon) {
      setTimeout(() => {
        window.fitAddon.fit();
        if (socket && term) {
          const { cols, rows } = term;
          socket.emit("resize", { cols, rows });
        }
      }, 10);
    }
  }
  
  function handleMouseUp() {
    isResizing = false;
    document.removeEventListener('mousemove', handleMouseMove);
    document.removeEventListener('mouseup', handleMouseUp);
  }
  
  // Touch events for mobile
  splitter.addEventListener('touchstart', (e) => {
    isResizing = true;
    startX = e.touches[0].clientX;
    startTerminalWidth = terminalPanel.offsetWidth;
    startChatWidth = chatPanel.offsetWidth;
    
    document.addEventListener('touchmove', handleTouchMove, { passive: false });
    document.addEventListener('touchend', handleTouchEnd);
    
    e.preventDefault();
  });
  
  function handleTouchMove(e) {
    if (!isResizing) return;
    
    const containerWidth = container.offsetWidth;
    const deltaX = e.touches[0].clientX - startX;
    const newTerminalWidth = startTerminalWidth + deltaX;
    const newChatWidth = startChatWidth - deltaX;
    
    // Calculate percentages
    const terminalPercent = (newTerminalWidth / containerWidth) * 100;
    const chatPercent = (newChatWidth / containerWidth) * 100;
    
    // Apply constraints (50% min/max for each panel)
    const constrainedTerminalPercent = Math.max(50, Math.min(90, terminalPercent));
    const constrainedChatPercent = Math.max(10, Math.min(50, chatPercent));
    
    // Normalize to ensure they add up to 100%
    const totalPercent = constrainedTerminalPercent + constrainedChatPercent;
    const normalizedTerminalPercent = (constrainedTerminalPercent / totalPercent) * 100;
    const normalizedChatPercent = (constrainedChatPercent / totalPercent) * 100;
    
    terminalPanel.style.width = `${normalizedTerminalPercent}%`;
    chatPanel.style.width = `${normalizedChatPercent}%`;
    
    e.preventDefault();
  }
  
  function handleTouchEnd() {
    isResizing = false;
    document.removeEventListener('touchmove', handleTouchMove);
    document.removeEventListener('touchend', handleTouchEnd);
  }
  
  // Prevent text selection while dragging
  splitter.addEventListener('selectstart', (e) => {
    e.preventDefault();
  });
  
  console.log('Resizable panels initialized');
}




