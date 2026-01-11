# ESPN NCAAF MCP Server

Model Context Protocol (MCP) server for ESPN college football (NCAAF) data.

## Overview

This MCP server provides access to comprehensive NCAAF data from ESPN's public API, including:

- Game scores and schedules
- Team information and statistics
- Conference standings
- Rankings (AP Poll, Coaches Poll, CFP)
- Player statistics
- Weather data
- Betting odds
- And more...

## Installation

### Option 1: Docker (Recommended) 🐳

**Quick start:**
```bash
cd espn-ncaaf-mcp
docker build -t espn-ncaaf-mcp:latest .
docker run -it --rm espn-ncaaf-mcp:latest
```

**Using Docker Compose:**
```bash
docker-compose up
```

**Using Make:**
```bash
make build    # Build image
make run      # Run container
```

See [DOCKER.md](./DOCKER.md) for detailed Docker instructions or [QUICKSTART.md](./QUICKSTART.md) for a quick guide.

### Option 2: Local Installation

**Prerequisites:**
- Python 3.10 or higher
- pip

**Setup:**

1. Navigate to the project directory:
```bash
cd espn-ncaaf-mcp
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
pip install -e .
```

4. (Optional) Copy environment variables:
```bash
cp .env.example .env
```

## Configuration

Environment variables (optional, defaults provided):

- `ESPN_API_BASE_URL` - ESPN API base URL (default: https://site.api.espn.com)
- `RATE_LIMIT_REQUESTS_PER_SECOND` - Rate limit (default: 1.0)
- `CACHE_MAX_SIZE` - Cache max size (default: 500)
- `CACHE_TTL_LIVE_GAMES` - Live games cache TTL in seconds (default: 30)
- `CACHE_TTL_COMPLETED_GAMES` - Completed games cache TTL in seconds (default: 300)
- `LOG_LEVEL` - Logging level (default: INFO)

## Usage

### Running Locally

```bash
python -m espn_ncaaf_mcp.server
```

### Running with Docker

**Quick start:**
```bash
docker build -t espn-ncaaf-mcp:latest .
docker run -it --rm espn-ncaaf-mcp:latest
```

**Using Docker Compose:**
```bash
docker-compose up
```

See [DOCKER.md](./DOCKER.md) for detailed Docker instructions.

### With MCP Client

The server communicates via stdio using the MCP protocol. Configure your MCP client (e.g., Claude Desktop) to use this server.

**Quick setup for Claude Desktop (Docker):**
```json
{
  "mcpServers": {
    "espn-ncaaf-mcp": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "espn-ncaaf-mcp:latest"]
    }
  }
}
```

📖 **For detailed integration instructions, see [INTEGRATION.md](./INTEGRATION.md)** - includes setup for:
- Claude Desktop (macOS, Windows, Linux)
- Cline, Aider, Continue, and other MCP clients
- Docker, local installation, and Docker Compose methods
- Troubleshooting and verification steps

## Available Tools

The server provides **15 tools** for comprehensive NCAAF data access:

### Core Tools
1. **`espn_ncaaf_scoreboard`** - Game scores and schedules
2. **`espn_ncaaf_summary`** - Detailed game information
3. **`espn_ncaaf_team`** - Team metadata
4. **`espn_ncaaf_standings`** - Conference standings

### Extended Data Tools
5. **`espn_ncaaf_rankings`** - AP/Coaches/CFP Rankings
6. **`espn_ncaaf_news`** - Latest news articles
7. **`espn_ncaaf_schedule`** - Team schedules
8. **`espn_ncaaf_roster`** - Team rosters
9. **`espn_ncaaf_weather`** - Weather conditions

### Advanced Features
10. **`espn_ncaaf_event_odds`** - Betting odds
11. **`espn_ncaaf_boxscore`** - Detailed player/team stats
12. **`espn_ncaaf_play_by_play`** - Play-by-play data
13. **`espn_ncaaf_injuries`** - Injury reports (experimental)
14. **`espn_ncaaf_highlights`** - Video highlights (experimental)
15. **`espn_ncaaf_game_summary`** - Unified aggregator tool

### Example Usage

**Scoreboard:**
```json
{
  "tool": "espn_ncaaf_scoreboard",
  "arguments": {
    "date": "2025-11-22"
  }
}
```

**Game Summary:**
```json
{
  "tool": "espn_ncaaf_game_summary",
  "arguments": {
    "event_id": "401282093"
  }
}
```

## Project Structure

```
espn-ncaaf-mcp/
├── src/
│   └── espn_ncaaf_mcp/
│       ├── __init__.py
│       ├── server.py              # Main MCP server
│       ├── tools/                 # Tool implementations
│       ├── api/                   # ESPN API client
│       ├── cache/                 # Caching layer
│       ├── schemas/               # Pydantic schemas
│       ├── utils/                 # Utility functions
│       └── errors/                # Error handling
├── tests/                         # Test suite
├── docs/                          # Documentation
└── scripts/                       # Utility scripts
```

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black src/
ruff check src/
```

## Status

**Current Version:** 0.1.0  
**Status:** ✅ All Tools Implemented

### Implemented
- ✅ Project structure
- ✅ Core infrastructure (API client, cache, error handling)
- ✅ All 15 tools (14 core + 1 aggregator)
- ✅ MCP server with full tool registration
- ✅ Comprehensive error handling
- ✅ Caching and rate limiting

### Ready For
- 🧪 Testing with real ESPN API
- 📚 Documentation completion
- 🚀 Deployment

## License

This project is for research and educational purposes. ESPN's API is unofficial and subject to their terms of service.

## Author

Goldmann LLC

