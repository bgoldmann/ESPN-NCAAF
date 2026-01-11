# Quick Start Guide - ESPN NCAAF MCP Server

Get up and running with the ESPN NCAAF MCP Server in minutes!

---

## 🐳 Docker (Recommended)

### 1. Build the Image

```bash
cd espn-ncaaf-mcp
docker build -t espn-ncaaf-mcp:latest .
```

### 2. Run the Container

```bash
docker run -it --rm espn-ncaaf-mcp:latest
```

### 3. Or Use Docker Compose

```bash
docker-compose up
```

**That's it!** The server is now running and ready to accept MCP client connections.

---

## 💻 Local Development

### 1. Install Dependencies

```bash
cd espn-ncaaf-mcp
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

### 2. Run the Server

```bash
python -m espn_ncaaf_mcp.server
```

---

## 🔧 Using Make (Optional)

If you have `make` installed:

```bash
make build    # Build Docker image
make run      # Run with docker-compose
make logs     # View logs
make stop     # Stop container
```

---

## 📱 Connect to Claude Desktop

1. **Copy example configuration:**
   ```bash
   # macOS
   cp examples/claude_desktop_config.example.json ~/Library/Application\ Support/Claude/claude_desktop_config.json
   
   # Windows
   copy examples\claude_desktop_config.example.json %APPDATA%\Claude\claude_desktop_config.json
   
   # Linux
   cp examples/claude_desktop_config.example.json ~/.config/Claude/claude_desktop_config.json
   ```

2. **Restart Claude Desktop**

3. **Test it!** Ask Claude:
   - "Get today's NCAAF games"
   - "Show me Alabama's schedule"
   - "What are the current AP Top 25 rankings?"

📖 **For detailed integration instructions, see [INTEGRATION.md](./INTEGRATION.md)**

---

## ✅ Verify Installation

The server should start and wait for MCP client connections. You should see logs indicating:
- Server initialized
- Cache configured
- API client ready
- Tools registered

---

## 🆘 Troubleshooting

**Container exits immediately:**
- Ensure you're using `-i` flag for interactive mode
- Check logs: `docker-compose logs`

**Can't connect from Claude:**
- Verify Docker is running
- Check the config JSON syntax
- Restart Claude Desktop

**Rate limiting issues:**
- Adjust `RATE_LIMIT_REQUESTS_PER_SECOND` in environment variables

---

## 📚 Next Steps

- Read [DOCKER.md](./DOCKER.md) for detailed Docker instructions
- Read [README.md](./README.md) for full documentation
- Check [IMPLEMENTATION_COMPLETE.md](./IMPLEMENTATION_COMPLETE.md) for feature list

---

**Ready to go!** 🚀

