# PRD.md — ESPN NCAAF MCP Server (v2.0)

**Project Title:** ESPN NCAAF Model Context Protocol (MCP) Server  
**Version:** 2.0  
**Author:** Goldmann LLC  
**Date:** January 2025  
**Status:** ✅ Research Extended + Implementation Ready  
**Repository:** `espn-ncaaf-mcp`  

---

## 1. Overview

The ESPN NCAAF MCP Server v2.0 provides ESPN public API integration for NCAAF (college football) data under the Model Context Protocol (MCP).  
This version introduces **14 tools**, normalized schemas, and data aggregation capabilities across NCAAF scoreboards, odds, teams, schedules, box scores, athletes, injuries, weather, rankings, and more.

The goal: a unified, cache-optimized, AI-ready NCAAF API layer compatible with ProbWin.ai, SportsGameApp, and other LLM-based analytics engines.

**Key Differences from NFL:**
- 133+ FBS teams (vs 32 NFL teams)
- Conference-based structure (vs divisions)
- Rankings (AP Poll, Coaches Poll, CFP Rankings)
- Season types: Preseason, Regular, Postseason/Bowl Games
- Limited odds data (ESPN BET primarily)

---

## 2. Complete Tool List (v2.0)

| Tool | Description | API Source | Status |
|------|--------------|-------------|--------|
| `espn_ncaaf_scoreboard` | NCAAF games with scores and statuses | site.api.espn.com | ✅ |
| `espn_ncaaf_event_odds` | NCAAF betting lines (moneyline/spread/ou) | sports.core.api.espn.com / embedded | ✅ |
| `espn_ncaaf_play_by_play` | NCAAF play-by-play per event | site.web.api.espn.com | ✅ |
| `espn_ncaaf_team` | NCAAF team metadata | site.api.espn.com | ✅ |
| `espn_ncaaf_standings` | NCAAF conference standings | site.api.espn.com | ✅ |
| `espn_ncaaf_rankings` | AP/Coaches/CFP Rankings | site.api.espn.com | 🆕 |
| `espn_ncaaf_news` | Latest NCAAF news/articles | site.api.espn.com | 🆕 |
| `espn_ncaaf_summary` | NCAAF event-level summary stats | site.api.espn.com | 🆕 |
| `espn_ncaaf_boxscore` | Detailed NCAAF player/team stats | core event.boxscore ref | 🆕 |
| `espn_ncaaf_roster` | NCAAF team player roster | site.api.espn.com | 🆕 |
| `espn_ncaaf_schedule` | NCAAF team/league schedule | site.api.espn.com | 🆕 |
| `espn_ncaaf_injuries` | NCAAF injury reports | site.api.espn.com | 🧪 |
| `espn_ncaaf_highlights` | NCAAF game video clips | site.api.espn.com | 🧪 |
| `espn_ncaaf_weather` | NCAAF game weather conditions | site.api.espn.com | 🆕 |
| `espn_ncaaf_game_summary` | Unified NCAAF summary aggregator | internal composite | 🧠 |

---

## 3. Example Schemas

### 3.1 `espn_ncaaf_scoreboard`
```json
{
  "date": "2025-11-22",
  "games": [{
    "event_id": "401282093",
    "sport": "football",
    "league": "college-football",
    "name": "Alabama vs Auburn",
    "status": {"type": "STATUS_FINAL", "detail": "Final"},
    "home_team": {"name": "Auburn", "abbreviation": "AUB", "score": 21},
    "away_team": {"name": "Alabama", "abbreviation": "ALA", "score": 24},
    "week": 12,
    "season_type": "regular",
    "conference_game": true,
    "venue": {
      "name": "Jordan-Hare Stadium",
      "city": "Auburn",
      "state": "AL"
    }
  }]
}
```

### 3.2 `espn_ncaaf_event_odds`
```json
{
  "event_id": "401282093",
  "bookmakers": [{
    "provider": "ESPN BET",
    "spread": -3.5,
    "over_under": 48.5,
    "home_team": {"moneyline": 150, "spread_odds": -110},
    "away_team": {"moneyline": -175, "spread_odds": -110}
  }],
  "note": "Limited to ESPN BET primarily. For comprehensive odds, integrate with The Odds API."
}
```

### 3.3 `espn_ncaaf_summary`
```json
{
  "event_id": "401282093",
  "final_score": "24-21",
  "game_note": "Iron Bowl",
  "leaders": {
    "home": {"name": "Payton Thorne", "pass_yds": 234, "rush_yds": 45, "tds": 2},
    "away": {"name": "Jalen Milroe", "pass_yds": 267, "rush_yds": 54, "tds": 2}
  },
  "team_stats": {
    "home": {"total_yds": 385, "rushing_yds": 185, "passing_yds": 200},
    "away": {"total_yds": 342, "rushing_yds": 98, "passing_yds": 244}
  },
  "conference_game": true
}
```

### 3.4 `espn_ncaaf_boxscore`
```json
{
  "event_id": "401282093",
  "teams": [{
    "team_id": "2",
    "name": "Alabama Crimson Tide",
    "abbreviation": "ALA",
    "players": [
      {
        "name": "Jalen Milroe",
        "position": "QB",
        "jersey": "4",
        "stats": {
          "pass_yds": 267,
          "pass_tds": 2,
          "pass_int": 1,
          "rush_yds": 54,
          "rush_tds": 0,
          "rating": 145.2
        }
      }
    ],
    "team_stats": {
      "total_yds": 342,
      "rushing_yds": 98,
      "passing_yds": 244,
      "turnovers": 2,
      "first_downs": 18
    }
  }]
}
```

### 3.5 `espn_ncaaf_roster`
```json
{
  "team_id": "2",
  "team_name": "Alabama Crimson Tide",
  "conference": "SEC",
  "roster": [{
    "athlete_id": "4362628",
    "name": "Jalen Milroe",
    "position": "QB",
    "jersey": "4",
    "status": "Active",
    "height": "6'2\"",
    "weight": 220,
    "class": "Junior",
    "hometown": "Katy, TX"
  }]
}
```

### 3.6 `espn_ncaaf_schedule`
```json
{
  "team_id": "2",
  "team_name": "Alabama Crimson Tide",
  "conference": "SEC",
  "season": 2025,
  "schedule": [{
    "event_id": "401282093",
    "date": "2025-11-22T20:00:00Z",
    "week": 12,
    "opponent": "Auburn Tigers",
    "opponent_id": "130",
    "opponent_abbreviation": "AUB",
    "home_away": "away",
    "status": "FINAL",
    "result": "W",
    "score": "24-21",
    "conference_game": true,
    "venue": "Jordan-Hare Stadium"
  }]
}
```

### 3.7 `espn_ncaaf_standings`
```json
{
  "season": 2025,
  "season_type": "regular",
  "conferences": [{
    "conference_id": "1",
    "conference_name": "SEC",
    "division": null,
    "teams": [{
      "team_id": "2",
      "team_name": "Alabama Crimson Tide",
      "abbreviation": "ALA",
      "overall_record": {"wins": 10, "losses": 2},
      "conference_record": {"wins": 7, "losses": 1},
      "home_record": {"wins": 6, "losses": 0},
      "away_record": {"wins": 4, "losses": 2},
      "points_for": 385,
      "points_against": 245
    }]
  }]
}
```

### 3.8 `espn_ncaaf_rankings`
```json
{
  "season": 2025,
  "week": 12,
  "polls": [{
    "poll_type": "AP Top 25",
    "poll_id": "1",
    "rankings": [{
      "rank": 1,
      "team_id": "61",
      "team_name": "Georgia Bulldogs",
      "abbreviation": "UGA",
      "points": 1575,
      "first_place_votes": 45,
      "previous_rank": 1
    }]
  }, {
    "poll_type": "Coaches Poll",
    "poll_id": "2",
    "rankings": [...]
  }, {
    "poll_type": "College Football Playoff",
    "poll_id": "3",
    "rankings": [...]
  }]
}
```

### 3.9 `espn_ncaaf_injuries`
```json
{
  "league": "college-football",
  "team_id": "2",
  "team_name": "Alabama Crimson Tide",
  "injuries": [{
    "player_name": "Jalen Milroe",
    "player_id": "4362628",
    "position": "QB",
    "injury": "Ankle sprain",
    "status": "Questionable",
    "date": "2025-11-20"
  }]
}
```

### 3.10 `espn_ncaaf_highlights`
```json
{
  "event_id": "401282093",
  "videos": [{
    "title": "Milroe throws game-winning TD pass",
    "duration": 45,
    "thumbnail": "https://a.espncdn.com/video/milroe-td.jpg",
    "url": "https://www.espn.com/video/clip/_/id/401282093"
  }]
}
```

### 3.11 `espn_ncaaf_weather`
```json
{
  "event_id": "401282093",
  "venue": "Jordan-Hare Stadium",
  "weather": {
    "displayName": "Sunny",
    "temperature": 68,
    "highTemperature": 72,
    "lowTemperature": 55,
    "windSpeed": 5,
    "windDirection": "NE",
    "conditionId": "1"
  },
  "note": "Weather data primarily available for outdoor games. Indoor/dome games may not have weather data."
}
```

### 3.12 `espn_ncaaf_news`
```json
{
  "articles": [{
    "headline": "Alabama defeats Auburn in Iron Bowl thriller",
    "summary": "Jalen Milroe leads Crimson Tide to 24-21 victory...",
    "author": "Chris Low",
    "published_date": "2025-11-22T23:30:00Z",
    "url": "https://www.espn.com/college-football/story/_/id/...",
    "image": "https://a.espncdn.com/media/..."
  }]
}
```

### 3.13 `espn_ncaaf_game_summary`
```json
{
  "event_id": "401282093",
  "sport": "football",
  "league": "college-football",
  "week": 12,
  "season_type": "regular",
  "game_note": "Iron Bowl",
  "summary": {
    "winner": "Alabama Crimson Tide",
    "final_score": "24-21",
    "top_performers": [
      {"name": "Jalen Milroe", "stat": "267 pass yds, 2 TDs"},
      {"name": "Payton Thorne", "stat": "234 pass yds, 2 TDs"}
    ],
    "weather": {"condition": "Sunny", "temperature": 68},
    "odds": {"home_ml": 150, "away_ml": -175, "spread": -3.5},
    "conference_game": true,
    "attendance": 87451
  }
}
```

---

## 4. NCAAF-Specific Data Structures

### League Information
- **League ID:** `23`
- **Sport ID:** `20`
- **Full UID:** `s:20~l:23`
- **Path:** `/sports/football/college-football/`

### Season Types
- `1` = Preseason
- `2` = Regular Season
- `3` = Postseason/Bowl Games

### Conference/Group IDs
- **FBS:** `80`
- **SEC:** `1`
- **Big Ten:** `5`
- **ACC:** `2`
- **Big 12:** `4`
- **Pac-12:** `9`
- **AAC:** `151`
- **Mountain West:** `17`
- **MAC:** `15`
- **Sun Belt:** `37`
- **Conference USA:** `12`
- **Independent:** `18`

### Team ID Examples
- Alabama: `2`
- Auburn: `130`
- Georgia: `61`
- Ohio State: `194`
- Michigan: `130`
- Texas: `251`
- Oklahoma: `201`
- Clemson: `228`
- Notre Dame: `87`
- LSU: `99`

**Note:** Team IDs are consistent across seasons. 133+ FBS teams total.

---

## 5. API Endpoints

### Base URLs
- `site.api.espn.com` - Main game data, scores, teams
- `sports.core.api.espn.com` - Core sports data, odds
- `site.web.api.espn.com` - Web-specific data, play-by-play

### Endpoint Patterns

| Tool | Endpoint Pattern |
|------|------------------|
| `espn_ncaaf_scoreboard` | `GET /apis/site/v2/sports/football/college-football/scoreboard` |
| `espn_ncaaf_summary` | `GET /apis/site/v2/sports/football/college-football/summary?event={eventId}` |
| `espn_ncaaf_team` | `GET /apis/site/v2/sports/football/college-football/teams/{teamId}` |
| `espn_ncaaf_standings` | `GET /apis/site/v2/sports/football/college-football/standings` |
| `espn_ncaaf_rankings` | `GET /apis/site/v2/sports/football/college-football/rankings` |
| `espn_ncaaf_news` | `GET /apis/site/v2/sports/football/college-football/news` |
| `espn_ncaaf_schedule` | `GET /apis/site/v2/sports/football/college-football/teams/{teamId}/schedule` |

### Query Parameters

**Scoreboard:**
- `dates` (optional): `YYYYMMDD` format (e.g., `20251122`)
- `week` (optional): Week number (1-15+)
- `seasonType` (optional): `1`=Preseason, `2`=Regular, `3`=Postseason
- `groups` (optional): Conference/group ID (e.g., `80` for FBS)
- `limit` (optional): Limit number of results

**Summary:**
- `event` (required): Event/game ID

**Standings:**
- `season` (optional): Season year (e.g., `2025`)
- `seasonType` (optional): Season type
- `group` (optional): Conference/group ID

**Schedule:**
- `teamId` (required): Team ID in URL path
- `season` (optional): Season year
- `seasonType` (optional): Season type

---

## 6. Error Handling

- Graceful degradation for unstable endpoints (injuries, highlights)
- Zod schema validation with error messages
- Cached fallback (30s LRU for live data, 5min for static data)
- Exponential backoff for ESPN 429/403 responses
- NCAAF-specific error handling:
  - Missing weather data (indoor/dome games)
  - Limited odds data (ESPN BET only, may not be available for all games)
  - Conference/group filtering edge cases
  - Rankings may not be available during off-season
  - Future games may have incomplete data

---

## 7. Caching & Rate Control

| Setting | Value |
|----------|--------|
| Cache TTL (Live Games) | 30 seconds |
| Cache TTL (Completed Games) | 5 minutes |
| Cache TTL (Static Data) | 1 hour |
| Cache TTL (Standings) | 15 minutes |
| Cache TTL (Rankings) | 1 hour |
| Cache TTL (News) | 10 minutes |
| Cache TTL (Odds) | 5 minutes |
| Max Entries | 500 |
| Rate Limit | 1 req/sec per endpoint |
| Fallback | Use cached JSON |

**Note:** Rankings update weekly, standings update after games complete. Adjust cache TTL accordingly.

---

## 8. Odds Data Limitations & Integration

### ESPN API Odds Limitations
- **Primary Provider:** ESPN BET only
- **Availability:** Not all games have odds
- **Markets:** Spread, over/under, moneyline (when available)
- **Historical:** Limited historical odds data

### Recommended Integration
For comprehensive odds data, integrate with **The Odds API**:

- **Sport Key:** `americanfootball_ncaaf`
- **Multiple Sportsbooks:** DraftKings, FanDuel, BetMGM, Caesars, etc.
- **Real-time & Historical:** Full odds history
- **Multiple Markets:** Spreads, totals, moneylines, props

**See:** `THE_ODDS_API_RESEARCH_REPORT.md` for details.

### Implementation Strategy
1. Use ESPN API for game data (scores, stats, weather)
2. Use The Odds API for comprehensive odds
3. Map ESPN event IDs to The Odds API event IDs (may require manual mapping)
4. Combine data sources in `espn_ncaaf_game_summary` tool

---

## 9. Integration & AI Usage

Ideal for:
- ProbWin.ai NCAAF prediction pipelines
- n8n / LangGraph agents for NCAAF analysis
- College football dashboards and fantasy tools
- AI commentary generation (NCAAF game summaries, betting analysis)
- NCAAF betting intelligence and strategy automation
- Conference-specific analysis and tracking
- Rankings monitoring and CFP prediction

**NCAAF-Specific Use Cases:**
- Conference standings tracking
- AP/Coaches/CFP Rankings analysis
- Rivalry game identification (e.g., Iron Bowl, The Game)
- Bowl game predictions
- Conference championship analysis
- CFP playoff scenarios

---

## 10. Comparison: NCAAF vs NFL MCP

| Feature | NFL | NCAAF |
|---------|-----|-------|
| **Teams** | 32 | 133+ FBS |
| **Structure** | Divisions | Conferences |
| **Rankings** | ❌ Not applicable | ✅ AP/Coaches/CFP |
| **Season Types** | Regular/Playoffs | Preseason/Regular/Postseason |
| **Odds Data** | More comprehensive | Limited (ESPN BET) |
| **Conference Games** | Division games | Conference games |
| **Rivalry Games** | Limited tagging | Game notes (e.g., "Iron Bowl") |
| **Bowl Games** | N/A | Postseason bowl games |
| **CFP** | N/A | College Football Playoff |

---

## 11. Implementation Considerations

### Team ID Mapping
- Maintain mapping of team IDs to names/abbreviations
- Handle team ID changes (rare but possible)
- Support both numeric IDs and abbreviations

### Conference Handling
- Filter by conference/group ID
- Handle conference realignments
- Support independent teams

### Rankings
- AP Poll typically released Sunday after games
- Coaches Poll similar timing
- CFP Rankings released Tuesday evenings (starting Week 9)
- Rankings not available during off-season

### Season Types
- Preseason: Limited games, less data
- Regular: Full data availability
- Postseason: Bowl games, CFP, conference championships

### Weather Data
- Primarily outdoor games
- Indoor/dome games may not have weather
- Weather critical for betting (wind, rain, cold)

### Odds Integration
- ESPN odds embedded in scoreboard/summary
- Limited availability
- Recommend The Odds API for comprehensive odds
- Map ESPN event IDs to The Odds API event IDs

---

## 12. Testing & Validation

### Test Cases

1. **Scoreboard**
   - Current date
   - Specific week
   - Past date (completed games)
   - Future date (upcoming games)
   - Conference filtering

2. **Summary**
   - Valid event ID
   - Invalid event ID
   - Live game
   - Completed game
   - Future game

3. **Team**
   - Team ID
   - Team abbreviation
   - All teams

4. **Standings**
   - Current season
   - Different season types
   - Conference filtering

5. **Rankings**
   - During season (should have data)
   - Off-season (may be empty)
   - Different poll types

6. **Odds**
   - Games with odds
   - Games without odds
   - Multiple providers (if available)

### Sample Test URLs

```bash
# Scoreboard for today
https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard

# Scoreboard for specific date
https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?dates=20251122

# Scoreboard for specific week
https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?week=12&seasonType=2

# Specific game summary
https://site.api.espn.com/apis/site/v2/sports/football/college-football/summary?event=401282093

# Team information
https://site.api.espn.com/apis/site/v2/sports/football/college-football/teams/2

# Standings
https://site.api.espn.com/apis/site/v2/sports/football/college-football/standings?season=2025&seasonType=2

# Rankings
https://site.api.espn.com/apis/site/v2/sports/football/college-football/rankings

# Team schedule
https://site.api.espn.com/apis/site/v2/sports/football/college-football/teams/2/schedule?season=2025
```

---

## 13. References

- ESPN Public APIs (unofficial): 
  - `site.api.espn.com`
  - `sports.core.api.espn.com`
  - `site.web.api.espn.com`
- Model Context Protocol SDK: https://github.com/modelcontextprotocol/sdk
- Community Docs: https://github.com/pseudo-r/Public-ESPN-API
- ESPN NCAAF API Research: `ESPN_NCAAF_API_RESEARCH_REPORT.md`
- The Odds API Research: `THE_ODDS_API_RESEARCH_REPORT.md`
- NFL MCP Server PRD: `PRD_ESPN_MCP_Server_v2.0.md` (reference)

---

## 14. Implementation Checklist

### Phase 1: Core Endpoints
- [ ] Implement `espn_ncaaf_scoreboard`
- [ ] Implement `espn_ncaaf_summary`
- [ ] Implement `espn_ncaaf_team`
- [ ] Add error handling
- [ ] Add basic caching

### Phase 2: Extended Data
- [ ] Implement `espn_ncaaf_standings`
- [ ] Implement `espn_ncaaf_schedule`
- [ ] Implement `espn_ncaaf_rankings` (unique to NCAAF)
- [ ] Implement `espn_ncaaf_news`
- [ ] Extract weather data

### Phase 3: Advanced Features
- [ ] Extract odds data from scoreboard/summary
- [ ] Implement `espn_ncaaf_boxscore`
- [ ] Implement `espn_ncaaf_play_by_play`
- [ ] Implement `espn_ncaaf_roster`
- [ ] Add data normalization

### Phase 4: Integration
- [ ] Integrate with The Odds API for comprehensive odds
- [ ] Implement `espn_ncaaf_game_summary` aggregator
- [ ] Add conference filtering
- [ ] Add rankings aggregation
- [ ] Add comprehensive error handling
- [ ] Documentation and examples

### Phase 5: Testing & Optimization
- [ ] Test all endpoints with real data
- [ ] Validate schemas
- [ ] Optimize caching
- [ ] Add rate limiting protection
- [ ] Performance testing

---

**Status:** ✅ Research Complete - Ready for Implementation  
**Last Updated:** January 2025  
**Author:** Goldmann LLC

