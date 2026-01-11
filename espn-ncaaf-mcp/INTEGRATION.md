# MCP Client Integration Guide

This guide explains how to integrate the ESPN NCAAF MCP Server with various MCP clients, including Claude Desktop and other compatible clients.

---

## Table of Contents

- [Claude Desktop](#claude-desktop)
  - [macOS](#macos)
  - [Windows](#windows)
  - [Linux](#linux)
- [Other MCP Clients](#other-mcp-clients)
  - [Cline](#cline)
  - [Aider](#aider)
  - [Continue](#continue)
  - [Generic MCP Client](#generic-mcp-client)
- [Integration Methods](#integration-methods)
  - [Docker (Recommended)](#docker-recommended)
  - [Local Installation](#local-installation)
  - [Docker Compose](#docker-compose)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)

---

## Claude Desktop

### macOS

1. **Locate the configuration file:**
   ```bash
   ~/Library/Application Support/Claude/claude_desktop_config.json
   ```

2. **Create or edit the configuration file:**
   ```bash
   mkdir -p ~/Library/Application\ Support/Claude
   nano ~/Library/Application\ Support/Claude/claude_desktop_config.json
   ```

3. **Add the MCP server configuration:**

   **Option A: Using Docker (Recommended)**
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "docker",
         "args": [
           "run",
           "-i",
           "--rm",
           "espn-ncaaf-mcp:latest"
         ]
       }
     }
   }
   ```

   **Option B: Using Local Installation**
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "python",
         "args": [
           "-m",
           "espn_ncaaf_mcp.server"
         ],
         "env": {
           "PYTHONPATH": "/path/to/espn-ncaaf-mcp"
         }
       }
     }
   }
   ```

   **Option C: Using Docker Compose Wrapper Script**
   
   First, create a wrapper script at `/usr/local/bin/espn-ncaaf-mcp`:
   ```bash
   #!/bin/bash
   cd /path/to/espn-ncaaf-mcp
   docker-compose run --rm espn-ncaaf-mcp
   ```
   
   Make it executable:
   ```bash
   chmod +x /usr/local/bin/espn-ncaaf-mcp
   ```
   
   Then configure Claude Desktop:
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "/usr/local/bin/espn-ncaaf-mcp"
       }
     }
   }
   ```

4. **Restart Claude Desktop** to load the new configuration.

### Windows

1. **Locate the configuration file:**
   ```
   %APPDATA%\Claude\claude_desktop_config.json
   ```
   
   Or navigate to:
   ```
   C:\Users\<YourUsername>\AppData\Roaming\Claude\claude_desktop_config.json
   ```

2. **Create or edit the configuration file** using Notepad or your preferred editor.

3. **Add the MCP server configuration:**

   **Option A: Using Docker (Recommended)**
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "docker",
         "args": [
           "run",
           "-i",
           "--rm",
           "espn-ncaaf-mcp:latest"
         ]
       }
     }
   }
   ```

   **Option B: Using Local Installation**
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "python",
         "args": [
           "-m",
           "espn_ncaaf_mcp.server"
         ],
         "env": {
           "PYTHONPATH": "C:\\path\\to\\espn-ncaaf-mcp"
         }
       }
     }
   }
   ```

   **Option C: Using PowerShell Wrapper Script**
   
   Create `C:\Users\<YourUsername>\bin\espn-ncaaf-mcp.ps1`:
   ```powershell
   #!/usr/bin/env pwsh
   Set-Location "C:\path\to\espn-ncaaf-mcp"
   docker-compose run --rm espn-ncaaf-mcp
   ```
   
   Configure Claude Desktop:
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "pwsh",
         "args": [
           "-File",
           "C:\\Users\\<YourUsername>\\bin\\espn-ncaaf-mcp.ps1"
         ]
       }
     }
   }
   ```

4. **Restart Claude Desktop** to load the new configuration.

### Linux

1. **Locate the configuration file:**
   ```bash
   ~/.config/Claude/claude_desktop_config.json
   ```

2. **Create or edit the configuration file:**
   ```bash
   mkdir -p ~/.config/Claude
   nano ~/.config/Claude/claude_desktop_config.json
   ```

3. **Add the MCP server configuration:**

   **Option A: Using Docker (Recommended)**
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "docker",
         "args": [
           "run",
           "-i",
           "--rm",
           "espn-ncaaf-mcp:latest"
         ]
       }
     }
   }
   ```

   **Option B: Using Local Installation**
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "python3",
         "args": [
           "-m",
           "espn_ncaaf_mcp.server"
         ],
         "env": {
           "PYTHONPATH": "/path/to/espn-ncaaf-mcp"
         }
       }
     }
   }
   ```

4. **Restart Claude Desktop** to load the new configuration.

---

## Other MCP Clients

### Cline

Cline is a VS Code extension that supports MCP servers.

1. **Install Cline extension** in VS Code.

2. **Configure in VS Code settings** (`settings.json`):
   ```json
   {
     "cline.mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "docker",
         "args": [
           "run",
           "-i",
           "--rm",
           "espn-ncaaf-mcp:latest"
         ]
       }
     }
   }
   ```

   Or for local installation:
   ```json
   {
     "cline.mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "python",
         "args": [
           "-m",
           "espn_ncaaf_mcp.server"
         ]
       }
     }
   }
   ```

3. **Reload VS Code** to apply changes.

### Aider

Aider supports MCP servers through configuration.

1. **Create or edit `~/.aider/config.json`:**
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "docker",
         "args": [
           "run",
           "-i",
           "--rm",
           "espn-ncaaf-mcp:latest"
         ]
       }
     }
   }
   ```

2. **Restart Aider** to load the configuration.

### Continue

Continue is a VS Code extension for AI coding assistance.

1. **Configure in Continue settings** (`~/.continue/config.json`):
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "docker",
         "args": [
           "run",
           "-i",
           "--rm",
           "espn-ncaaf-mcp:latest"
         ]
       }
     }
   }
   ```

2. **Reload Continue** to apply changes.

### Generic MCP Client

For any MCP-compatible client, use the stdio transport:

**Docker:**
```bash
docker run -i --rm espn-ncaaf-mcp:latest
```

**Local:**
```bash
python -m espn_ncaaf_mcp.server
```

The server communicates via JSON-RPC over stdio, which is the standard MCP transport.

---

## Integration Methods

### Docker (Recommended)

**Advantages:**
- Isolated environment
- Consistent across platforms
- Easy to update
- No local Python dependencies

**Configuration:**
```json
{
  "mcpServers": {
    "espn-ncaaf-mcp": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "espn-ncaaf-mcp:latest"
      ]
    }
  }
}
```

**Prerequisites:**
- Docker installed and running
- Docker image built: `docker build -t espn-ncaaf-mcp:latest .`

### Local Installation

**Advantages:**
- Faster startup
- Direct access to code
- Easier debugging

**Configuration:**
```json
{
  "mcpServers": {
    "espn-ncaaf-mcp": {
      "command": "python",
      "args": [
        "-m",
        "espn_ncaaf_mcp.server"
      ],
      "env": {
        "PYTHONPATH": "/path/to/espn-ncaaf-mcp"
      }
    }
  }
}
```

**Prerequisites:**
- Python 3.10+ installed
- Dependencies installed: `pip install -r requirements.txt && pip install -e .`

### Docker Compose

**Advantages:**
- Environment variable management
- Volume mounts
- Restart policies

**Create wrapper script** (`/usr/local/bin/espn-ncaaf-mcp`):
```bash
#!/bin/bash
cd /path/to/espn-ncaaf-mcp
docker-compose run --rm espn-ncaaf-mcp
```

**Make executable:**
```bash
chmod +x /usr/local/bin/espn-ncaaf-mcp
```

**Configuration:**
```json
{
  "mcpServers": {
    "espn-ncaaf-mcp": {
      "command": "/usr/local/bin/espn-ncaaf-mcp"
    }
  }
}
```

---

## Verification

### Test Docker Integration

1. **Verify Docker image exists:**
   ```bash
   docker images | grep espn-ncaaf-mcp
   ```

2. **Test container runs:**
   ```bash
   docker run --rm espn-ncaaf-mcp:latest python -c "import espn_ncaaf_mcp; print('✓ OK')"
   ```

3. **Test MCP server starts:**
   ```bash
   echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}}' | docker run -i --rm espn-ncaaf-mcp:latest
   ```

### Test Local Installation

1. **Verify Python module:**
   ```bash
   python -c "import espn_ncaaf_mcp; print('✓ OK')"
   ```

2. **Test MCP server starts:**
   ```bash
   echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}}' | python -m espn_ncaaf_mcp.server
   ```

### Verify in Claude Desktop

1. **Check Claude Desktop logs:**
   - macOS: `~/Library/Logs/Claude/claude_desktop.log`
   - Windows: `%APPDATA%\Claude\logs\claude_desktop.log`
   - Linux: `~/.local/share/Claude/logs/claude_desktop.log`

2. **Look for MCP server connection messages:**
   - Should see "Connected to MCP server: espn-ncaaf-mcp"
   - No error messages about connection failures

3. **Test a tool in Claude:**
   - Ask Claude: "Get the current NCAAF scoreboard"
   - Should see the `espn_ncaaf_scoreboard` tool being called
   - Should receive game data

---

## Troubleshooting

### Docker Issues

**Problem: Docker command not found**
- **Solution:** Install Docker Desktop and ensure it's running
- **Verify:** `docker --version`

**Problem: Image not found**
- **Solution:** Build the image first: `docker build -t espn-ncaaf-mcp:latest .`
- **Verify:** `docker images | grep espn-ncaaf-mcp`

**Problem: Permission denied**
- **Solution:** Add user to docker group (Linux) or ensure Docker Desktop is running (macOS/Windows)
- **Verify:** `docker ps`

**Problem: Container exits immediately**
- **Solution:** Ensure `-i` flag is used for interactive mode
- **Check:** MCP servers require stdin, so interactive mode is required

### Local Installation Issues

**Problem: Module not found**
- **Solution:** Install in editable mode: `pip install -e .`
- **Verify:** `python -c "import espn_ncaaf_mcp"`

**Problem: Python version too old**
- **Solution:** Use Python 3.10 or higher
- **Verify:** `python --version`

**Problem: Dependencies missing**
- **Solution:** Install requirements: `pip install -r requirements.txt`
- **Verify:** `pip list | grep mcp`

### Claude Desktop Issues

**Problem: Server not appearing in Claude**
- **Solution:** 
  1. Check configuration file syntax (valid JSON)
  2. Restart Claude Desktop completely
  3. Check logs for errors

**Problem: Configuration file not found**
- **Solution:** Create the directory and file manually
- **Verify:** File exists at the correct path

**Problem: JSON syntax error**
- **Solution:** Validate JSON syntax using a JSON validator
- **Common issues:** Trailing commas, missing quotes, incorrect brackets

**Problem: Tools not available**
- **Solution:**
  1. Check server is connected (look in logs)
  2. Verify server is running (Docker or local)
  3. Test server manually to ensure it responds

### Network Issues

**Problem: Cannot reach ESPN API**
- **Solution:** 
  1. Check internet connection
  2. Verify ESPN API URLs are correct
  3. Check firewall settings

**Problem: Rate limiting errors**
- **Solution:** 
  1. Increase `RATE_LIMIT_REQUESTS_PER_SECOND` in environment
  2. Check cache is working (reduces API calls)
  3. Wait and retry

### Debugging Tips

1. **Enable debug logging:**
   ```json
   {
     "mcpServers": {
       "espn-ncaaf-mcp": {
         "command": "docker",
         "args": [
           "run",
           "-i",
           "--rm",
           "-e",
           "LOG_LEVEL=DEBUG",
           "espn-ncaaf-mcp:latest"
         ]
       }
     }
   }
   ```

2. **Test server manually:**
   ```bash
   # Docker
   docker run -i --rm espn-ncaaf-mcp:latest
   
   # Local
   python -m espn_ncaaf_mcp.server
   ```

3. **Check Claude Desktop logs:**
   - Look for MCP-related errors
   - Check for connection timeouts
   - Verify JSON-RPC messages are being exchanged

4. **Validate configuration:**
   ```bash
   # Test JSON syntax
   python -m json.tool claude_desktop_config.json
   ```

---

## Advanced Configuration

### Custom Environment Variables

**Docker with custom env:**
```json
{
  "mcpServers": {
    "espn-ncaaf-mcp": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "-e",
        "LOG_LEVEL=DEBUG",
        "-e",
        "CACHE_MAX_SIZE=1000",
        "espn-ncaaf-mcp:latest"
      ]
    }
  }
}
```

**Local with custom env:**
```json
{
  "mcpServers": {
    "espn-ncaaf-mcp": {
      "command": "python",
      "args": [
        "-m",
        "espn_ncaaf_mcp.server"
      ],
      "env": {
        "LOG_LEVEL": "DEBUG",
        "CACHE_MAX_SIZE": "1000",
        "PYTHONPATH": "/path/to/espn-ncaaf-mcp"
      }
    }
  }
}
```

### Multiple MCP Servers

You can configure multiple MCP servers in the same configuration file:

```json
{
  "mcpServers": {
    "espn-ncaaf-mcp": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "espn-ncaaf-mcp:latest"
      ]
    },
    "another-mcp-server": {
      "command": "python",
      "args": [
        "-m",
        "another_mcp_server"
      ]
    }
  }
}
```

---

## Support

For issues or questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review [DOCKER.md](./DOCKER.md) for Docker-specific issues
3. Check the main [README.md](./README.md) for general information
4. Review server logs for detailed error messages

---

**Last Updated:** January 2025

