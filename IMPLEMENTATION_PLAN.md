# ESPN NCAAF MCP Server - Implementation Plan

**Project:** ESPN NCAAF Model Context Protocol (MCP) Server v2.0  
**Date:** January 2025  
**Status:** 📋 Planning Phase  
**Author:** Goldmann LLC

---

## 📋 Executive Summary

This document outlines the comprehensive implementation plan for building the ESPN NCAAF MCP Server v2.0. The server will provide 14 tools for accessing NCAAF data from ESPN's public API, following the Model Context Protocol (MCP) standard.

**Key Objectives:**
- Build a production-ready MCP server with 14 NCAAF tools
- Implement robust caching and rate limiting
- Provide normalized, AI-ready data schemas
- Support integration with ProbWin.ai and other LLM-based analytics engines
- Handle 133+ FBS teams and conference-based structures

---

## 🏗️ Technical Architecture

### Technology Stack

**Recommended: Python**
- **MCP SDK:** `mcp` (official Python SDK from Anthropic)
- **HTTP Client:** `httpx` (async HTTP client with connection pooling)
- **Schema Validation:** `pydantic` (v2) for request/response validation
- **Caching:** `cachetools` with LRU cache
- **Rate Limiting:** Custom implementation with exponential backoff
- **Logging:** `structlog` for structured logging
- **Testing:** `pytest` with `pytest-asyncio`

**Alternative: TypeScript/Node.js**
- **MCP SDK:** `@modelcontextprotocol/sdk`
- **HTTP Client:** `node-fetch` or `axios`
- **Schema Validation:** `zod`
- **Caching:** `node-cache` or `lru-cache`
- **Rate Limiting:** `bottleneck` or custom implementation

**Decision:** Python recommended for:
- Better async/await patterns for API calls
- Strong ecosystem for data processing
- Easier integration with existing Python-based tools (ProbWin.ai)
- Better error handling and retry logic

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    MCP Client (Claude/ChatGPT)              │
└───────────────────────────┬─────────────────────────────────┘
                            │ JSON-RPC
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              ESPN NCAAF MCP Server                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  MCP Protocol Handler (JSON-RPC)                      │  │
│  └───────────────────┬──────────────────────────────────┘  │
│                      │                                        │
│  ┌───────────────────▼──────────────────────────────────┐  │
│  │  Tool Router (14 Tools)                               │  │
│  │  - espn_ncaaf_scoreboard                             │  │
│  │  - espn_ncaaf_event_odds                             │  │
│  │  - espn_ncaaf_play_by_play                           │  │
│  │  - espn_ncaaf_team                                   │  │
│  │  - espn_ncaaf_standings                             │  │
│  │  - espn_ncaaf_rankings                               │  │
│  │  - espn_ncaaf_news                                  │  │
│  │  - espn_ncaaf_summary                               │  │
│  │  - espn_ncaaf_boxscore                             │  │
│  │  - espn_ncaaf_roster                                │  │
│  │  - espn_ncaaf_schedule                              │  │
│  │  - espn_ncaaf_injuries                              │  │
│  │  - espn_ncaaf_highlights                           │  │
│  │  - espn_ncaaf_weather                               │  │
│  │  - espn_ncaaf_game_summary                          │  │
│  └───────────────────┬──────────────────────────────────┘  │
│                      │                                        │
│  ┌───────────────────▼──────────────────────────────────┐  │
│  │  ESPN API Client Layer                               │  │
│  │  - HTTP Client (httpx)                              │  │
│  │  - Rate Limiter (1 req/sec)                         │  │
│  │  - Retry Logic (exponential backoff)                 │  │
│  │  - Error Handler                                    │  │
│  └───────────────────┬──────────────────────────────────┘  │
│                      │                                        │
│  ┌───────────────────▼──────────────────────────────────┐  │
│  │  Cache Layer (LRU Cache)                             │  │
│  │  - Live Games: 30s TTL                               │  │
│  │  - Completed Games: 5min TTL                        │  │
│  │  - Static Data: 1hr TTL                             │  │
│  │  - Standings: 15min TTL                             │  │
│  │  - Rankings: 1hr TTL                                │  │
│  └───────────────────┬──────────────────────────────────┘  │
│                      │                                        │
│  ┌───────────────────▼──────────────────────────────────┐  │
│  │  Data Normalization Layer                            │  │
│  │  - Schema Validation (Pydantic)                      │  │
│  │  - Data Transformation                              │  │
│  │  - Error Normalization                               │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              ESPN Public API Endpoints                     │
│  - site.api.espn.com                                       │
│  - sports.core.api.espn.com                               │
│  - site.web.api.espn.com                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
espn-ncaaf-mcp/
├── README.md                          # Project documentation
├── CHANGELOG.md                       # Version history
├── pyproject.toml                     # Python project config
├── requirements.txt                   # Python dependencies
├── .env.example                       # Environment variables template
├── .gitignore                        # Git ignore rules
│
├── src/
│   └── espn_ncaaf_mcp/
│       ├── __init__.py
│       ├── server.py                  # Main MCP server entry point
│       │
│       ├── tools/                     # Tool implementations
│       │   ├── __init__.py
│       │   ├── scoreboard.py          # espn_ncaaf_scoreboard
│       │   ├── event_odds.py          # espn_ncaaf_event_odds
│       │   ├── play_by_play.py        # espn_ncaaf_play_by_play
│       │   ├── team.py                # espn_ncaaf_team
│       │   ├── standings.py           # espn_ncaaf_standings
│       │   ├── rankings.py            # espn_ncaaf_rankings
│       │   ├── news.py                # espn_ncaaf_news
│       │   ├── summary.py             # espn_ncaaf_summary
│       │   ├── boxscore.py            # espn_ncaaf_boxscore
│       │   ├── roster.py              # espn_ncaaf_roster
│       │   ├── schedule.py            # espn_ncaaf_schedule
│       │   ├── injuries.py            # espn_ncaaf_injuries
│       │   ├── highlights.py          # espn_ncaaf_highlights
│       │   ├── weather.py             # espn_ncaaf_weather
│       │   └── game_summary.py        # espn_ncaaf_game_summary (aggregator)
│       │
│       ├── api/                       # ESPN API client
│       │   ├── __init__.py
│       │   ├── client.py              # HTTP client with rate limiting
│       │   ├── endpoints.py          # Endpoint URL builders
│       │   └── models.py              # ESPN API response models
│       │
│       ├── cache/                     # Caching layer
│       │   ├── __init__.py
│       │   └── manager.py             # Cache manager with TTL logic
│       │
│       ├── schemas/                   # Pydantic schemas
│       │   ├── __init__.py
│       │   ├── scoreboard.py          # Scoreboard response schema
│       │   ├── odds.py                # Odds response schema
│       │   ├── team.py                # Team response schema
│       │   ├── standings.py            # Standings response schema
│       │   ├── rankings.py            # Rankings response schema
│       │   ├── summary.py             # Summary response schema
│       │   ├── boxscore.py           # Boxscore response schema
│       │   └── common.py              # Common shared schemas
│       │
│       ├── utils/                     # Utility functions
│       │   ├── __init__.py
│       │   ├── date_utils.py          # Date parsing/formatting
│       │   ├── team_utils.py          # Team ID mapping
│       │   ├── conference_utils.py    # Conference ID mapping
│       │   └── validators.py          # Input validators
│       │
│       └── errors/                    # Error handling
│           ├── __init__.py
│           └── exceptions.py         # Custom exceptions
│
├── tests/                            # Test suite
│   ├── __init__.py
│   ├── conftest.py                   # Pytest configuration
│   ├── test_tools/                   # Tool tests
│   │   ├── test_scoreboard.py
│   │   ├── test_event_odds.py
│   │   ├── test_team.py
│   │   └── ...
│   ├── test_api/                     # API client tests
│   │   ├── test_client.py
│   │   └── test_endpoints.py
│   ├── test_cache/                   # Cache tests
│   │   └── test_manager.py
│   └── fixtures/                     # Test fixtures
│       └── sample_responses/         # Sample ESPN API responses
│
├── docs/                             # Documentation
│   ├── api_reference.md              # API tool reference
│   ├── examples.md                   # Usage examples
│   └── deployment.md                 # Deployment guide
│
└── scripts/                          # Utility scripts
    ├── setup.sh                      # Setup script
    └── test_endpoints.py             # Endpoint testing script
```

---

## 🔧 Implementation Phases

### Phase 1: Foundation & Core Infrastructure (Week 1)

**Goal:** Set up project structure, core infrastructure, and implement 3-4 essential tools.

**Tasks:**
1. **Project Setup**
   - [ ] Initialize Python project with `pyproject.toml`
   - [ ] Set up virtual environment
   - [ ] Install dependencies (mcp, httpx, pydantic, cachetools, pytest)
   - [ ] Configure logging (structlog)
   - [ ] Set up `.env` for configuration
   - [ ] Create `.gitignore`

2. **Core Infrastructure**
   - [ ] Implement ESPN API client (`api/client.py`)
     - HTTP client with httpx
     - Rate limiter (1 req/sec)
     - Retry logic with exponential backoff
     - Error handling
   - [ ] Implement cache manager (`cache/manager.py`)
     - LRU cache with TTL support
     - Different TTLs per data type
   - [ ] Create common schemas (`schemas/common.py`)
     - Team, Venue, Status, Weather schemas
   - [ ] Set up error handling (`errors/exceptions.py`)
     - Custom exceptions (APIError, CacheError, ValidationError)

3. **Core Tools (Priority 1)**
   - [ ] `espn_ncaaf_scoreboard` - Game scores and schedules
   - [ ] `espn_ncaaf_summary` - Detailed game information
   - [ ] `espn_ncaaf_team` - Team metadata
   - [ ] `espn_ncaaf_standings` - Conference standings

4. **Testing**
   - [ ] Unit tests for API client
   - [ ] Unit tests for cache manager
   - [ ] Integration tests for core tools
   - [ ] Test with real ESPN API endpoints

**Deliverables:**
- Working MCP server with 4 core tools
- Caching and rate limiting functional
- Basic error handling
- Test suite with >80% coverage

---

### Phase 2: Extended Data Tools (Week 2)

**Goal:** Implement remaining data retrieval tools.

**Tasks:**
1. **Extended Tools**
   - [ ] `espn_ncaaf_rankings` - AP/Coaches/CFP Rankings
   - [ ] `espn_ncaaf_news` - Latest news articles
   - [ ] `espn_ncaaf_schedule` - Team schedules
   - [ ] `espn_ncaaf_roster` - Team rosters
   - [ ] `espn_ncaaf_weather` - Weather data extraction

2. **Data Normalization**
   - [ ] Create comprehensive Pydantic schemas
   - [ ] Implement data transformation functions
   - [ ] Handle missing/optional fields gracefully

3. **Testing**
   - [ ] Unit tests for each new tool
   - [ ] Test edge cases (missing data, future games, etc.)
   - [ ] Validate schemas with real API responses

**Deliverables:**
- 9 total tools implemented
- Comprehensive schema validation
- Edge case handling

---

### Phase 3: Advanced Features (Week 3)

**Goal:** Implement advanced tools and data aggregation.

**Tasks:**
1. **Advanced Tools**
   - [ ] `espn_ncaaf_event_odds` - Betting odds extraction
   - [ ] `espn_ncaaf_boxscore` - Detailed player/team stats
   - [ ] `espn_ncaaf_play_by_play` - Play-by-play data
   - [ ] `espn_ncaaf_injuries` - Injury reports (experimental)
   - [ ] `espn_ncaaf_highlights` - Video highlights (experimental)

2. **Aggregation Tool**
   - [ ] `espn_ncaaf_game_summary` - Unified game summary
     - Combines data from multiple tools
     - Aggregates scoreboard, odds, weather, summary
     - Provides AI-ready comprehensive view

3. **Optimization**
   - [ ] Optimize cache hit rates
   - [ ] Improve error messages
   - [ ] Add request batching where possible

4. **Testing**
   - [ ] Integration tests for aggregation tool
   - [ ] Performance testing
   - [ ] Load testing with multiple concurrent requests

**Deliverables:**
- All 14 tools implemented
- Game summary aggregator working
- Performance optimized

---

### Phase 4: Integration & Polish (Week 4)

**Goal:** Integrate with external APIs, add documentation, and finalize.

**Tasks:**
1. **External Integration (Optional)**
   - [ ] Research The Odds API integration
   - [ ] Create mapping between ESPN event IDs and Odds API
   - [ ] Enhance `espn_ncaaf_event_odds` with Odds API data
   - [ ] Update `espn_ncaaf_game_summary` to include comprehensive odds

2. **Documentation**
   - [ ] Write comprehensive README
   - [ ] Create API reference documentation
   - [ ] Add usage examples
   - [ ] Document deployment process
   - [ ] Create workflow examples (similar to NFL workflow)

3. **Error Handling & Logging**
   - [ ] Comprehensive error messages
   - [ ] Structured logging for debugging
   - [ ] Health check endpoint (if needed)

4. **Final Testing**
   - [ ] End-to-end testing with MCP client
   - [ ] Test with Claude Desktop App
   - [ ] Validate all 14 tools
   - [ ] Test with various edge cases

5. **Deployment Preparation**
   - [ ] Create Dockerfile (if containerizing)
   - [ ] Set up CI/CD pipeline (optional)
   - [ ] Create deployment documentation

**Deliverables:**
- Production-ready MCP server
- Complete documentation
- Integration with external APIs (optional)
- Deployment-ready

---

## 🛠️ Tool Implementation Details

### Tool 1: `espn_ncaaf_scoreboard`

**Purpose:** Get NCAAF games with scores and statuses for a date/week.

**Parameters:**
- `date` (optional): Date in YYYY-MM-DD format or "today"
- `week` (optional): Week number (1-15+)
- `season_type` (optional): "preseason", "regular", "postseason"
- `conference_id` (optional): Conference/group ID filter

**Implementation:**
```python
async def espn_ncaaf_scoreboard(
    date: Optional[str] = None,
    week: Optional[int] = None,
    season_type: Optional[str] = None,
    conference_id: Optional[int] = None
) -> ScoreboardResponse:
    # Build endpoint URL
    # Check cache
    # Make API request
    # Parse and normalize response
    # Cache result
    # Return normalized schema
```

**Cache TTL:** 30 seconds (live games), 5 minutes (completed games)

**Error Handling:**
- Invalid date format
- No games found
- API errors (429, 500, etc.)

---

### Tool 2: `espn_ncaaf_event_odds`

**Purpose:** Get betting odds (moneyline, spread, over/under) for a game.

**Parameters:**
- `event_id` (required): ESPN event/game ID

**Implementation:**
- Extract odds from scoreboard/summary endpoints
- Parse ESPN BET odds
- Normalize to standard format
- Optional: Integrate with The Odds API for comprehensive odds

**Cache TTL:** 5 minutes

**Error Handling:**
- Odds not available (some games don't have odds)
- Invalid event_id

---

### Tool 3: `espn_ncaaf_summary`

**Purpose:** Get detailed game summary with stats, leaders, weather.

**Parameters:**
- `event_id` (required): ESPN event/game ID

**Implementation:**
- Call summary endpoint
- Extract team stats, player leaders, weather
- Normalize to schema

**Cache TTL:** 30 seconds (live), 5 minutes (completed)

---

### Tool 4: `espn_ncaaf_team`

**Purpose:** Get team metadata and information.

**Parameters:**
- `team_id` (optional): Team ID or abbreviation
- If not provided, return all teams

**Implementation:**
- Support team ID or abbreviation lookup
- Return team metadata, colors, logos, venue

**Cache TTL:** 1 hour (static data)

---

### Tool 5: `espn_ncaaf_standings`

**Purpose:** Get conference standings and team records.

**Parameters:**
- `season` (optional): Season year (default: current)
- `season_type` (optional): "regular" or "postseason"
- `conference_id` (optional): Filter by conference

**Implementation:**
- Parse standings endpoint
- Normalize conference/division structure
- Calculate win percentages, point differentials

**Cache TTL:** 15 minutes

---

### Tool 6: `espn_ncaaf_rankings`

**Purpose:** Get AP Poll, Coaches Poll, and CFP Rankings.

**Parameters:**
- `season` (optional): Season year
- `week` (optional): Week number
- `poll_type` (optional): "ap", "coaches", "cfp", or "all"

**Implementation:**
- Parse rankings endpoint
- Support multiple poll types
- Handle rankings not available (off-season)

**Cache TTL:** 1 hour (rankings update weekly)

---

### Tool 7: `espn_ncaaf_news`

**Purpose:** Get latest NCAAF news articles.

**Parameters:**
- `limit` (optional): Number of articles (default: 20)

**Implementation:**
- Parse news endpoint
- Return headlines, summaries, authors, dates

**Cache TTL:** 10 minutes

---

### Tool 8: `espn_ncaaf_schedule`

**Purpose:** Get team schedule for a season.

**Parameters:**
- `team_id` (required): Team ID
- `season` (optional): Season year
- `season_type` (optional): Season type

**Implementation:**
- Call team schedule endpoint
- Parse games with results (if completed)
- Include opponent info, venue, dates

**Cache TTL:** 1 hour (schedules don't change often)

---

### Tool 9: `espn_ncaaf_roster`

**Purpose:** Get team player roster.

**Parameters:**
- `team_id` (required): Team ID

**Implementation:**
- Extract roster from team endpoint
- Return players with positions, jersey numbers, stats

**Cache TTL:** 1 hour (rosters change infrequently)

---

### Tool 10: `espn_ncaaf_boxscore`

**Purpose:** Get detailed player and team statistics.

**Parameters:**
- `event_id` (required): ESPN event/game ID

**Implementation:**
- Extract boxscore from summary endpoint
- Parse player stats (passing, rushing, receiving, defense)
- Parse team stats (yards, turnovers, first downs)

**Cache TTL:** 5 minutes (completed games)

---

### Tool 11: `espn_ncaaf_play_by_play`

**Purpose:** Get play-by-play data for a game.

**Parameters:**
- `event_id` (required): ESPN event/game ID

**Implementation:**
- Extract plays from summary endpoint
- Parse drives, plays, scoring plays
- Return chronological play sequence

**Cache TTL:** 5 minutes (completed games)

---

### Tool 12: `espn_ncaaf_weather`

**Purpose:** Get weather conditions for a game.

**Parameters:**
- `event_id` (required): ESPN event/game ID

**Implementation:**
- Extract weather from scoreboard/summary
- Handle missing weather (indoor/dome games)
- Return temperature, wind, conditions

**Cache TTL:** 30 minutes (weather doesn't change during game)

---

### Tool 13: `espn_ncaaf_injuries` (Experimental)

**Purpose:** Get injury reports for teams/players.

**Parameters:**
- `team_id` (optional): Team ID filter

**Implementation:**
- Parse injuries endpoint (may be unstable)
- Return player injuries with status
- Graceful degradation if endpoint unavailable

**Cache TTL:** 1 hour

---

### Tool 14: `espn_ncaaf_highlights` (Experimental)

**Purpose:** Get video highlights for a game.

**Parameters:**
- `event_id` (required): ESPN event/game ID

**Implementation:**
- Parse highlights from summary/event endpoint
- Return video URLs, thumbnails, titles
- Graceful degradation if unavailable

**Cache TTL:** 1 hour

---

### Tool 15: `espn_ncaaf_game_summary` (Aggregator)

**Purpose:** Unified comprehensive game summary combining multiple data sources.

**Parameters:**
- `event_id` (required): ESPN event/game ID

**Implementation:**
- Call multiple tools internally:
  - `espn_ncaaf_summary`
  - `espn_ncaaf_event_odds`
  - `espn_ncaaf_weather`
  - `espn_ncaaf_boxscore` (optional)
- Aggregate data into unified schema
- Provide AI-ready comprehensive view

**Cache TTL:** 30 seconds (live), 5 minutes (completed)

---

## 🔒 Security & Best Practices

### Security Considerations

1. **Input Validation**
   - Validate all user inputs with Pydantic
   - Sanitize event IDs, team IDs, dates
   - Prevent injection attacks

2. **Rate Limiting**
   - Enforce 1 req/sec to ESPN API
   - Implement exponential backoff
   - Return cached data when rate limited

3. **Error Handling**
   - Don't expose internal errors to clients
   - Log errors securely
   - Return user-friendly error messages

4. **API Key Management** (if needed)
   - Store API keys in environment variables
   - Never commit keys to version control
   - Rotate keys regularly

### Best Practices

1. **Caching Strategy**
   - Aggressive caching for static data
   - Short TTL for live data
   - Cache key includes all parameters

2. **Error Recovery**
   - Graceful degradation (return cached data)
   - Retry with exponential backoff
   - Fallback to alternative endpoints if available

3. **Logging**
   - Structured logging with context
   - Log API requests/responses (sanitized)
   - Log cache hits/misses
   - Log errors with stack traces

4. **Testing**
   - Unit tests for all tools
   - Integration tests with real API
   - Mock API responses for unit tests
   - Test edge cases and error conditions

---

## 📊 Testing Strategy

### Unit Tests

- Test each tool independently
- Mock ESPN API responses
- Test error handling
- Test cache behavior
- Test schema validation

### Integration Tests

- Test with real ESPN API endpoints
- Test end-to-end tool execution
- Test cache TTL behavior
- Test rate limiting

### Performance Tests

- Test concurrent requests
- Test cache performance
- Test memory usage
- Test response times

### Test Coverage Goals

- **Unit Tests:** >90% coverage
- **Integration Tests:** All tools tested
- **Edge Cases:** Invalid inputs, missing data, API errors

---

## 🚀 Deployment Considerations

### Local Development

1. Install dependencies: `pip install -r requirements.txt`
2. Set environment variables: `.env` file
3. Run server: `python -m espn_ncaaf_mcp.server`
4. Test with MCP client

### Production Deployment

1. **Containerization (Optional)**
   - Dockerfile for containerization
   - Docker Compose for local testing

2. **Configuration**
   - Environment variables for config
   - Config file for complex settings

3. **Monitoring**
   - Logging to file/stdout
   - Health check endpoint (optional)
   - Metrics collection (optional)

4. **Scaling**
   - Stateless server (can scale horizontally)
   - Shared cache (Redis) for multi-instance (optional)

---

## 📝 Documentation Requirements

### README.md

- Project overview
- Installation instructions
- Quick start guide
- Tool reference
- Configuration options
- Examples

### API Reference

- All 14 tools documented
- Parameters and return types
- Example requests/responses
- Error codes

### Examples

- Basic usage examples
- Workflow examples (similar to NFL workflow)
- Integration examples
- Error handling examples

---

## 🎯 Success Criteria

### Functional Requirements

- ✅ All 14 tools implemented and working
- ✅ Proper error handling and validation
- ✅ Caching working correctly
- ✅ Rate limiting enforced
- ✅ Schema validation working

### Non-Functional Requirements

- ✅ Response time < 500ms (cached) or < 2s (API call)
- ✅ Test coverage > 80%
- ✅ Documentation complete
- ✅ Production-ready code quality

### Integration Requirements

- ✅ Works with Claude Desktop App
- ✅ Works with other MCP clients
- ✅ Compatible with ProbWin.ai
- ✅ Compatible with SportsGameApp

---

## 🔄 Next Steps

1. **Review this plan** with stakeholders
2. **Confirm technology stack** (Python vs TypeScript)
3. **Set up development environment**
4. **Begin Phase 1 implementation**
5. **Iterate based on feedback**

---

## 📚 References

- **PRD:** `PRD_ESPN_NCAAF_MCP_Server_v2.0.md`
- **Research Report:** `ESPN_NCAAF_API_RESEARCH_REPORT.md`
- **MCP Specification:** https://modelcontextprotocol.io
- **MCP Python SDK:** https://github.com/modelcontextprotocol/python-sdk
- **ESPN API Docs:** https://github.com/pseudo-r/Public-ESPN-API

---

**Status:** 📋 Ready for Review  
**Last Updated:** January 2025  
**Author:** Goldmann LLC

