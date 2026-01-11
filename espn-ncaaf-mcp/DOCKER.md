# Docker Setup for ESPN NCAAF MCP Server

This guide explains how to run the ESPN NCAAF MCP Server using Docker.

---

## Prerequisites

- Docker installed (version 20.10+)
- Docker Compose installed (optional, for docker-compose usage)

---

## Quick Start

### Using Docker

1. **Build the Docker image:**
```bash
cd espn-ncaaf-mcp
docker build -t espn-ncaaf-mcp:latest .
```

2. **Run the container:**
```bash
docker run -it --rm espn-ncaaf-mcp:latest
```

### Using Docker Compose

1. **Build and run:**
```bash
cd espn-ncaaf-mcp
docker-compose up --build
```

2. **Run in detached mode:**
```bash
docker-compose up -d
```

3. **View logs:**
```bash
docker-compose logs -f
```

4. **Stop the container:**
```bash
docker-compose down
```

---

## Configuration

### Environment Variables

You can configure the server using environment variables. Create a `.env` file or pass them directly:

**Using .env file:**
```bash
# Copy example
cp .env.example .env

# Edit .env with your settings
# Then run:
docker-compose up
```

**Using docker run:**
```bash
docker run -it --rm \
  -e RATE_LIMIT_REQUESTS_PER_SECOND=1.0 \
  -e CACHE_MAX_SIZE=500 \
  -e LOG_LEVEL=INFO \
  espn-ncaaf-mcp:latest
```

**Using docker-compose with .env:**
```yaml
# docker-compose.yml already references .env file
# Just create .env and docker-compose will use it
```

### Available Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ESPN_API_BASE_URL` | `https://site.api.espn.com` | ESPN API base URL |
| `RATE_LIMIT_REQUESTS_PER_SECOND` | `1.0` | Rate limit (requests per second) |
| `CACHE_MAX_SIZE` | `500` | Maximum cache entries |
| `CACHE_TTL_LIVE_GAMES` | `30` | Live games cache TTL (seconds) |
| `CACHE_TTL_COMPLETED_GAMES` | `300` | Completed games cache TTL (seconds) |
| `CACHE_TTL_STATIC_DATA` | `3600` | Static data cache TTL (seconds) |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |

---

## MCP Client Integration

📖 **For comprehensive integration instructions, see [INTEGRATION.md](./INTEGRATION.md)**

The integration guide includes:
- Claude Desktop setup (macOS, Windows, Linux)
- Other MCP clients (Cline, Aider, Continue)
- Docker, local, and Docker Compose methods
- Troubleshooting and verification

**Quick start for Claude Desktop (Docker):**

1. Edit Claude Desktop config:
   - **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

2. Add configuration:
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

3. Restart Claude Desktop

---

## Development

### Building for Development

```bash
# Build image
docker build -t espn-ncaaf-mcp:dev .

# Run with volume mount for live code changes
docker run -it --rm \
  -v $(pwd)/src:/app/src \
  espn-ncaaf-mcp:dev
```

### Debugging

**View container logs:**
```bash
docker-compose logs -f espn-ncaaf-mcp
```

**Execute shell in container:**
```bash
docker-compose exec espn-ncaaf-mcp /bin/bash
```

**Run Python interactively:**
```bash
docker-compose exec espn-ncaaf-mcp python
```

---

## Production Deployment

### Build Production Image

```bash
docker build -t espn-ncaaf-mcp:latest .
```

### Tag and Push to Registry

```bash
# Tag for your registry
docker tag espn-ncaaf-mcp:latest your-registry/espn-ncaaf-mcp:latest

# Push
docker push your-registry/espn-ncaaf-mcp:latest
```

### Run in Production

```bash
docker run -d \
  --name espn-ncaaf-mcp \
  --restart unless-stopped \
  -e LOG_LEVEL=INFO \
  your-registry/espn-ncaaf-mcp:latest
```

---

## Troubleshooting

### Container Exits Immediately

- Check logs: `docker-compose logs`
- Ensure stdin is open: `-i` flag or `stdin_open: true` in docker-compose
- Verify MCP protocol is working

### Rate Limiting Issues

- Increase `RATE_LIMIT_REQUESTS_PER_SECOND` if needed
- Check ESPN API response codes in logs

### Cache Issues

- Clear cache by restarting container
- Adjust cache TTLs if data is stale

### Permission Issues

- Container runs as non-root user (`mcpuser`)
- Ensure proper file permissions if mounting volumes

---

## Health Checks

Currently, the MCP server uses stdio for communication. For health checks, you might want to add a simple HTTP endpoint in the future.

---

## Examples

### Basic Usage
```bash
docker run -it --rm espn-ncaaf-mcp:latest
```

### With Custom Configuration
```bash
docker run -it --rm \
  -e CACHE_MAX_SIZE=1000 \
  -e LOG_LEVEL=DEBUG \
  espn-ncaaf-mcp:latest
```

### With Volume Mounts
```bash
docker run -it --rm \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/.env:/app/.env:ro \
  espn-ncaaf-mcp:latest
```

---

## Notes

- The MCP server communicates via stdio, so `-i` (interactive) flag is required
- For production, consider using a process manager or orchestration tool
- Logs are output to stdout/stderr by default
- Cache is in-memory and will be lost on container restart

---

**Last Updated:** January 2025

