# ESPN NCAAF Research & Documentation

This repository contains comprehensive research and documentation for ESPN's public API endpoints related to NCAAF (college football) games, odds, and betting intelligence.

## 📁 Project Structure

```
ESPN NCAAF/
├── README.md                                    # This file
├── CHANGELOG.md                                 # Project changelog
├── ESPN_NCAAF_API_RESEARCH_REPORT.md           # Deep research on ESPN NCAAF API
├── PRD_ESPN_MCP_Server_v2.0.md                 # NFL MCP Server PRD (reference)
├── THE_ODDS_API_RESEARCH_REPORT.md             # The Odds API research
├── ESPN_MCP_WORKFLOW_PROMPT.md                 # NFL workflow prompt (reference)
├── NCAAF-Advanced-Betting-Research-Full.md     # NCAAF betting strategies
├── Advanced-Betting-Bible.md                    # Multi-sport betting guide
├── Advanced-Betting-Bible-v2.md                 # Multi-sport betting guide (v2)
├── Advanced-Betting-Bible-v3.md                 # Multi-sport betting guide (v3)
└── Advanced-Betting-Bible-v4.md                 # Multi-sport betting guide (v4)
```

## 🎯 Purpose

This project documents:

1. **ESPN Public API Research** - Deep dive into ESPN's unofficial public API endpoints for NCAAF
2. **Betting Intelligence** - Advanced betting strategies and analytics for college football
3. **API Integration** - Documentation for building MCP servers and data pipelines
4. **Odds Data Sources** - Research on various odds APIs and data providers

## 📚 Key Documents

### API Research
- **[ESPN_NCAAF_API_RESEARCH_REPORT.md](./ESPN_NCAAF_API_RESEARCH_REPORT.md)** - Comprehensive research on ESPN's NCAAF API endpoints, data structures, and implementation guidelines

### Betting Research
- **[NCAAF-Advanced-Betting-Research-Full.md](./NCAAF-Advanced-Betting-Research-Full.md)** - Advanced betting strategies, metrics, and systems for college football
- **[Advanced-Betting-Bible.md](./Advanced-Betting-Bible.md)** - Multi-sport betting guide covering NBA, NCAAF, NHL, Soccer, and more

### Reference Documents
- **[PRD_ESPN_MCP_Server_v2.0.md](./PRD_ESPN_MCP_Server_v2.0.md)** - Product Requirements Document for ESPN NFL MCP Server (reference for NCAAF implementation)
- **[THE_ODDS_API_RESEARCH_REPORT.md](./THE_ODDS_API_RESEARCH_REPORT.md)** - Research on The Odds API for comprehensive odds data
- **[ESPN_MCP_WORKFLOW_PROMPT.md](./ESPN_MCP_WORKFLOW_PROMPT.md)** - NFL workflow automation prompt (reference for NCAAF workflows)

## 🔍 ESPN NCAAF API Overview

### Base URLs
- `site.api.espn.com` - Main game data, scores, teams
- `sports.core.api.espn.com` - Core sports data, odds
- `site.web.api.espn.com` - Web-specific data, play-by-play

### Key Endpoints
- **Scoreboard:** `/apis/site/v2/sports/football/college-football/scoreboard`
- **Game Summary:** `/apis/site/v2/sports/football/college-football/summary`
- **Teams:** `/apis/site/v2/sports/football/college-football/teams`
- **Standings:** `/apis/site/v2/sports/football/college-football/standings`
- **Rankings:** `/apis/site/v2/sports/football/college-football/rankings`
- **News:** `/apis/site/v2/sports/football/college-football/news`

### Key Features
- ✅ Game scores and schedules
- ✅ Team information and statistics
- ✅ Conference standings
- ✅ AP/Coaches/CFP Rankings
- ✅ Weather data for outdoor games
- ✅ Play-by-play and box scores
- ⚠️ Limited odds data (ESPN BET only)

## ⚠️ Important Notes

### API Status
- **Unofficial:** ESPN's API is not officially documented
- **No SLA:** No official support or service level agreement
- **May Change:** Endpoints may change without notice
- **Use at Your Own Risk:** Implement proper error handling and fallbacks

### Odds Data Limitations
- ESPN API provides limited odds (primarily ESPN BET)
- For comprehensive odds, integrate with:
  - The Odds API (`americanfootball_ncaaf`)
  - Sportsbook API
  - BallDontLie NCAAF API

### Rate Limiting
- No official rate limit documentation
- **Recommendation:** Implement 1-2 second delays between requests
- **Best Practice:** Aggressive caching (30s for live games, 5min for completed)

## 🚀 Implementation Recommendations

### For MCP Server
1. Follow the NFL MCP Server pattern (see PRD)
2. Adapt endpoints from `/nfl/` to `/college-football/`
3. Handle 133+ FBS teams (vs 32 NFL teams)
4. Implement conference/group filtering
5. Add rankings endpoints (unique to college football)

### Caching Strategy
| Data Type | Cache TTL |
|-----------|----------|
| Live Games | 30 seconds |
| Completed Games | 5 minutes |
| Team Data | 1 hour |
| Standings | 15 minutes |
| Rankings | 1 hour |
| News | 10 minutes |
| Odds | 5 minutes |

### Error Handling
- Graceful degradation with cached data
- Exponential backoff for retries
- Schema validation (Zod/Pydantic)
- Handle missing odds/weather data

## 📊 NCAAF-Specific Data

### League Information
- **League ID:** `23`
- **Sport ID:** `20`
- **Full UID:** `s:20~l:23`

### Team Count
- **FBS Teams:** 133+ teams
- **Conferences:** 10 FBS conferences + Independents

### Season Types
- `1` = Preseason
- `2` = Regular Season
- `3` = Postseason/Bowl Games

## 🔗 Related Resources

### External APIs
- [The Odds API](https://the-odds-api.com/sports/ncaaf-odds.html) - Comprehensive odds data
- [Sportsbook API](https://sportsbookapi.com/) - Real-time odds
- [BallDontLie NCAAF API](https://ncaaf.balldontlie.io/) - NCAAF-specific odds

### Community Resources
- [Public ESPN API Documentation](https://github.com/pseudo-r/Public-ESPN-API) - Community-maintained ESPN API docs
- [ESPN Scraper](https://github.com/andr3w321/espn_scraper) - Python package for scraping ESPN data

## 📝 Contributing

When adding new research or documentation:

1. **Update CHANGELOG.md** - Document all changes
2. **Follow existing patterns** - Maintain consistency with existing documents
3. **Include examples** - Provide sample requests/responses
4. **Document limitations** - Clearly note any restrictions or issues
5. **Test endpoints** - Verify all endpoints work before documenting

## 📄 License

This documentation is for research and educational purposes. ESPN's API is unofficial and subject to their terms of service.

## 🏗️ Future Work

- [ ] Build ESPN NCAAF MCP Server (similar to NFL MCP)
- [ ] Create NCAAF workflow automation prompts
- [ ] Integrate with The Odds API for comprehensive odds
- [ ] Add more detailed response schema documentation
- [ ] Create example implementations and code samples

## 📧 Contact

**Author:** Goldmann LLC  
**Last Updated:** January 2025

---

**Note:** This project focuses on research and documentation. For production implementations, ensure compliance with ESPN's terms of service and implement proper error handling, rate limiting, and caching strategies.

