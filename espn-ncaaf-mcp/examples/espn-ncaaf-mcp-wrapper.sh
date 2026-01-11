#!/bin/bash
# Wrapper script for Docker Compose integration
# Place this in /usr/local/bin/espn-ncaaf-mcp (or your preferred location)
# Make it executable: chmod +x /usr/local/bin/espn-ncaaf-mcp

# Update this path to your actual project directory
PROJECT_DIR="/path/to/espn-ncaaf-mcp"

cd "$PROJECT_DIR" || exit 1
docker-compose run --rm espn-ncaaf-mcp

