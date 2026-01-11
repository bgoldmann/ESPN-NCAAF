# Example Configuration Files

This directory contains example configuration files for integrating the ESPN NCAAF MCP Server with various MCP clients.

## Files

- **`claude_desktop_config.example.json`** - Docker-based configuration for Claude Desktop
- **`claude_desktop_config.local.example.json`** - Local Python installation configuration
- **`claude_desktop_config.docker-compose.example.json`** - Docker Compose wrapper script configuration

## Usage

### For Claude Desktop

1. **Copy the appropriate example file:**
   ```bash
   # macOS
   cp examples/claude_desktop_config.example.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
   
   # Windows
   copy examples\claude_desktop_config.example.json %APPDATA%\Claude\claude_desktop_config.json
   
   # Linux
   cp examples/claude_desktop_config.example.json ~/.config/Claude/claude_desktop_config.json
   ```

2. **Edit the file** to update paths if needed:
   - For local installation: Update `PYTHONPATH` to your actual project path
   - For Docker Compose: Update the wrapper script path

3. **Restart Claude Desktop**

### For Other MCP Clients

See [INTEGRATION.md](../INTEGRATION.md) for configuration examples for:
- Cline
- Aider
- Continue
- Generic MCP clients

## Notes

- Make sure Docker is running if using Docker-based configurations
- Ensure the Docker image is built: `docker build -t espn-ncaaf-mcp:latest .`
- For local installation, ensure dependencies are installed: `pip install -r requirements.txt && pip install -e .`
- Update paths in the configuration files to match your system

## Troubleshooting

If you encounter issues:
1. Check [INTEGRATION.md](../INTEGRATION.md) troubleshooting section
2. Verify Docker is running: `docker ps`
3. Test the server manually: `docker run -i --rm espn-ncaaf-mcp:latest`
4. Check Claude Desktop logs for errors

