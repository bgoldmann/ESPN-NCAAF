# ESPN API Extended Data Research - Additional MCP Tools

**Date:** January 2025  
**Purpose:** Deep research on additional ESPN API endpoints and embedded data for NCAAF MCP Server  
**Status:** ✅ Research Complete  
**Author:** Goldmann LLC

---

## 📋 Executive Summary

This document identifies **additional data points and endpoints** available in ESPN's API that can be extracted and added to the NCAAF MCP Server beyond the initial 14 tools. These additional tools will provide more comprehensive data for AI-powered analysis, betting intelligence, and advanced analytics.

**Key Findings:**
- ✅ Win probability data embedded in summary endpoint
- ✅ Drive charts and drive summaries available
- ✅ Individual player statistics endpoints
- ✅ Advanced team statistics (red zone, third down, time of possession)
- ✅ Game predictions and analytics
- ✅ Historical game data
- ✅ Player career/season statistics
- ⚠️ Some endpoints need verification/testing

---

## 🆕 Additional Tools Identified

### Tool 16: `espn_ncaaf_win_probability`

**Purpose:** Get win probability data for a game (live or historical).

**Data Source:** Embedded in summary endpoint under `winprobability` array

**Data Structure:**
```json
{
  "event_id": "401282093",
  "win_probability": [
    {
      "play_id": "12345",
      "period": 1,
      "clock": "15:00",
      "home_team_win_probability": 0.52,
      "away_team_win_probability": 0.48,
      "play_description": "Kickoff"
    },
    {
      "play_id": "12346",
      "period": 4,
      "clock": "0:00",
      "home_team_win_probability": 0.0,
      "away_team_win_probability": 1.0,
      "play_description": "Final"
    }
  ],
  "max_lead_change": {
    "home_team": 0.75,
    "away_team": 0.82,
    "time": "Q2 8:32"
  }
}
```

**Use Cases:**
- Game momentum analysis
- Betting intelligence (live betting)
- Game flow visualization
- Clutch performance analysis

**Cache TTL:** 30 seconds (live games), 5 minutes (completed games)

---

### Tool 17: `espn_ncaaf_drives`

**Purpose:** Get drive charts and drive summaries for a game.

**Data Source:** Embedded in summary endpoint under `drives` array

**Data Structure:**
```json
{
  "event_id": "401282093",
  "drives": [
    {
      "drive_id": "1",
      "team_id": "2",
      "team_name": "Alabama",
      "period": 1,
      "start_time": "15:00",
      "start_field": "OWN 25",
      "end_field": "OPP 45",
      "plays": 8,
      "yards": 30,
      "time_of_possession": "4:32",
      "result": "PUNT",
      "red_zone": false,
      "scoring_drive": false,
      "plays_detail": [
        {
          "play_id": "123",
          "down": 1,
          "distance": 10,
          "yard_line": "OWN 25",
          "result": "Rush for 5 yards",
          "yards_gained": 5
        }
      ]
    }
  ],
  "drive_summary": {
    "home_team": {
      "total_drives": 12,
      "scoring_drives": 4,
      "punts": 5,
      "turnovers": 2,
      "average_drive_length": "3:45",
      "red_zone_attempts": 3,
      "red_zone_scores": 2
    },
    "away_team": {
      "total_drives": 11,
      "scoring_drives": 5,
      "punts": 4,
      "turnovers": 1,
      "average_drive_length": "4:12",
      "red_zone_attempts": 4,
      "red_zone_scores": 3
    }
  }
}
```

**Use Cases:**
- Drive efficiency analysis
- Red zone efficiency tracking
- Time of possession analysis
- Field position analysis
- Play-calling patterns

**Cache TTL:** 5 minutes (completed games)

---

### Tool 18: `espn_ncaaf_player_stats`

**Purpose:** Get individual player statistics (season or career).

**Data Source:** 
- Player stats embedded in boxscore
- Potential endpoint: `GET /apis/site/v2/sports/football/college-football/athletes/{athleteId}/stats`

**Data Structure:**
```json
{
  "athlete_id": "4362628",
  "athlete_name": "Jalen Milroe",
  "team_id": "2",
  "team_name": "Alabama Crimson Tide",
  "position": "QB",
  "season": 2025,
  "season_type": "regular",
  "stats": {
    "passing": {
      "attempts": 245,
      "completions": 165,
      "completion_percentage": 67.3,
      "yards": 2845,
      "touchdowns": 23,
      "interceptions": 6,
      "rating": 158.2,
      "yards_per_attempt": 11.6,
      "long": 75
    },
    "rushing": {
      "attempts": 98,
      "yards": 542,
      "touchdowns": 8,
      "yards_per_carry": 5.5,
      "long": 45,
      "fumbles": 2
    },
    "total_touchdowns": 31,
    "total_yards": 3387
  },
  "game_log": [
    {
      "event_id": "401282093",
      "date": "2025-11-22",
      "opponent": "Auburn",
      "result": "W",
      "pass_yds": 267,
      "pass_tds": 2,
      "rush_yds": 54,
      "rush_tds": 0
    }
  ]
}
```

**Use Cases:**
- Player performance tracking
- Fantasy football analysis
- Player comparison
- Season/career statistics
- Performance trends

**Cache TTL:** 1 hour (season stats), 5 minutes (game stats)

**Status:** ⚠️ Endpoint needs verification

---

### Tool 19: `espn_ncaaf_advanced_stats`

**Purpose:** Get advanced team statistics (red zone, third down, efficiency metrics).

**Data Source:** Embedded in summary/boxscore endpoints

**Data Structure:**
```json
{
  "event_id": "401282093",
  "team_stats": {
    "home_team": {
      "team_id": "130",
      "team_name": "Auburn Tigers",
      "offense": {
        "red_zone_attempts": 3,
        "red_zone_scores": 2,
        "red_zone_touchdowns": 1,
        "red_zone_field_goals": 1,
        "red_zone_efficiency": 66.7,
        "third_down_conversions": 6,
        "third_down_attempts": 14,
        "third_down_efficiency": 42.9,
        "fourth_down_conversions": 1,
        "fourth_down_attempts": 2,
        "fourth_down_efficiency": 50.0,
        "time_of_possession": "32:15",
        "plays": 68,
        "yards_per_play": 5.7,
        "first_downs": 18,
        "first_downs_rushing": 8,
        "first_downs_passing": 9,
        "first_downs_penalty": 1
      },
      "defense": {
        "sacks": 3,
        "sack_yards": 18,
        "tackles_for_loss": 5,
        "qb_hits": 8,
        "passes_defended": 4,
        "interceptions": 1,
        "fumble_recoveries": 1,
        "forced_fumbles": 1
      },
      "special_teams": {
        "punts": 5,
        "punt_yards": 215,
        "punt_average": 43.0,
        "kickoff_returns": 3,
        "kickoff_return_yards": 78,
        "punt_returns": 2,
        "punt_return_yards": 15
      }
    },
    "away_team": {
      "team_id": "2",
      "team_name": "Alabama Crimson Tide",
      "offense": {
        "red_zone_attempts": 4,
        "red_zone_scores": 3,
        "red_zone_touchdowns": 2,
        "red_zone_field_goals": 1,
        "red_zone_efficiency": 75.0,
        "third_down_conversions": 7,
        "third_down_attempts": 15,
        "third_down_efficiency": 46.7,
        "fourth_down_conversions": 0,
        "fourth_down_attempts": 1,
        "fourth_down_efficiency": 0.0,
        "time_of_possession": "27:45",
        "plays": 65,
        "yards_per_play": 5.3,
        "first_downs": 19,
        "first_downs_rushing": 6,
        "first_downs_passing": 12,
        "first_downs_penalty": 1
      },
      "defense": {
        "sacks": 2,
        "sack_yards": 12,
        "tackles_for_loss": 4,
        "qb_hits": 6,
        "passes_defended": 5,
        "interceptions": 0,
        "fumble_recoveries": 0,
        "forced_fumbles": 0
      },
      "special_teams": {
        "punts": 4,
        "punt_yards": 168,
        "punt_average": 42.0,
        "kickoff_returns": 2,
        "kickoff_return_yards": 45,
        "punt_returns": 1,
        "punt_return_yards": 8
      }
    }
  }
}
```

**Use Cases:**
- Advanced analytics
- Betting intelligence (red zone efficiency, third down conversion rates)
- Team performance analysis
- Efficiency metrics
- Situational football analysis

**Cache TTL:** 5 minutes (completed games)

---

### Tool 20: `espn_ncaaf_game_predictions`

**Purpose:** Get game predictions, analytics, and pre-game analysis.

**Data Source:** 
- Potential endpoint: `GET /apis/site/v2/sports/football/college-football/predictions?event={eventId}`
- May be embedded in summary endpoint
- ESPN FPI (Football Power Index) data

**Data Structure:**
```json
{
  "event_id": "401282093",
  "prediction_date": "2025-11-20",
  "predictions": {
    "espn_fpi": {
      "home_team_win_probability": 0.42,
      "away_team_win_probability": 0.58,
      "home_team_spread": 3.5,
      "predicted_total": 48.5,
      "confidence": "Medium"
    },
    "expert_picks": [
      {
        "expert": "Kirk Herbstreit",
        "pick": "Alabama",
        "confidence": "High",
        "reasoning": "Alabama's passing attack vs Auburn's secondary"
      }
    ],
    "computer_models": {
      "model_1": {
        "name": "ESPN FPI",
        "home_win_prob": 0.42,
        "away_win_prob": 0.58
      }
    }
  }
}
```

**Use Cases:**
- Pre-game analysis
- Betting intelligence
- Model comparison
- Expert predictions aggregation

**Cache TTL:** 1 hour (pre-game), 5 minutes (post-game)

**Status:** ⚠️ Endpoint needs verification

---

### Tool 21: `espn_ncaaf_historical_games`

**Purpose:** Get historical game data for a team or between two teams.

**Data Source:** 
- Schedule endpoint with past seasons
- Head-to-head records embedded in team data

**Data Structure:**
```json
{
  "team_id": "2",
  "team_name": "Alabama Crimson Tide",
  "opponent_id": "130",
  "opponent_name": "Auburn Tigers",
  "head_to_head": {
    "total_games": 89,
    "alabama_wins": 50,
    "auburn_wins": 37,
    "ties": 2,
    "alabama_win_percentage": 57.3,
    "recent_games": [
      {
        "event_id": "401282093",
        "date": "2025-11-22",
        "season": 2025,
        "week": 12,
        "alabama_score": 24,
        "auburn_score": 21,
        "winner": "Alabama",
        "venue": "Jordan-Hare Stadium"
      }
    ]
  },
  "season_history": [
    {
      "season": 2025,
      "games": [
        {
          "event_id": "401282093",
          "date": "2025-11-22",
          "opponent": "Auburn",
          "result": "W",
          "score": "24-21"
        }
      ]
    }
  ]
}
```

**Use Cases:**
- Historical analysis
- Rivalry game tracking
- Head-to-head records
- Season history
- Trend analysis

**Cache TTL:** 1 hour (historical data doesn't change)

---

### Tool 22: `espn_ncaaf_team_stats_season`

**Purpose:** Get comprehensive team statistics for a season.

**Data Source:** 
- Standings endpoint with detailed stats
- Team endpoint with season statistics

**Data Structure:**
```json
{
  "team_id": "2",
  "team_name": "Alabama Crimson Tide",
  "season": 2025,
  "season_type": "regular",
  "overall_record": {
    "wins": 10,
    "losses": 2,
    "win_percentage": 0.833
  },
  "conference_record": {
    "wins": 7,
    "losses": 1,
    "win_percentage": 0.875
  },
  "offensive_stats": {
    "points_per_game": 35.2,
    "total_yards_per_game": 445.8,
    "rushing_yards_per_game": 185.3,
    "passing_yards_per_game": 260.5,
    "third_down_efficiency": 45.2,
    "red_zone_efficiency": 72.5,
    "turnovers": 12,
    "time_of_possession_avg": "32:15"
  },
  "defensive_stats": {
    "points_allowed_per_game": 18.5,
    "total_yards_allowed_per_game": 312.4,
    "rushing_yards_allowed_per_game": 125.8,
    "passing_yards_allowed_per_game": 186.6,
    "sacks": 38,
    "interceptions": 14,
    "forced_fumbles": 8,
    "turnovers_forced": 22
  },
  "special_teams_stats": {
    "field_goal_percentage": 85.7,
    "punt_average": 42.3,
    "kickoff_return_average": 22.5,
    "punt_return_average": 12.8
  },
  "rankings": {
    "offense_ypg_rank": 15,
    "defense_ypg_rank": 8,
    "scoring_offense_rank": 12,
    "scoring_defense_rank": 6
  }
}
```

**Use Cases:**
- Season-long analysis
- Team performance tracking
- Statistical rankings
- Offensive/defensive efficiency
- Special teams analysis

**Cache TTL:** 15 minutes (updates after games)

---

### Tool 23: `espn_ncaaf_scoring_summary`

**Purpose:** Get detailed scoring summary with play-by-play scoring events.

**Data Source:** Embedded in summary endpoint under `scoringPlays` or `plays` array

**Data Structure:**
```json
{
  "event_id": "401282093",
  "scoring_plays": [
    {
      "play_id": "1234",
      "period": 1,
      "clock": "8:32",
      "team": "Alabama",
      "team_id": "2",
      "play_type": "TOUCHDOWN",
      "play_description": "Jalen Milroe pass complete to Isaiah Bond for 15 yards (Touchdown)",
      "points": 7,
      "extra_point": {
        "attempted": true,
        "made": true,
        "points": 1
      },
      "score_after": {
        "home_team": 0,
        "away_team": 7
      }
    },
    {
      "play_id": "1235",
      "period": 2,
      "clock": "12:15",
      "team": "Auburn",
      "team_id": "130",
      "play_type": "FIELD_GOAL",
      "play_description": "Alex McPherson 42 yard field goal",
      "points": 3,
      "score_after": {
        "home_team": 3,
        "away_team": 7
      }
    }
  ],
  "scoring_summary": {
    "home_team": {
      "touchdowns": 3,
      "field_goals": 0,
      "safeties": 0,
      "two_point_conversions": 0,
      "total_points": 21
    },
    "away_team": {
      "touchdowns": 3,
      "field_goals": 1,
      "safeties": 0,
      "two_point_conversions": 0,
      "total_points": 24
    }
  }
}
```

**Use Cases:**
- Scoring analysis
- Play-by-play scoring
- Game flow visualization
- Scoring efficiency
- Clutch scoring plays

**Cache TTL:** 5 minutes (completed games)

---

### Tool 24: `espn_ncaaf_penalties`

**Purpose:** Get penalty information and penalty statistics for a game.

**Data Source:** Embedded in summary/boxscore endpoints

**Data Structure:**
```json
{
  "event_id": "401282093",
  "penalties": [
    {
      "play_id": "1236",
      "period": 2,
      "clock": "5:42",
      "team": "Alabama",
      "team_id": "2",
      "penalty_type": "Holding",
      "yards": 10,
      "accepted": true,
      "declined": false,
      "play_description": "Holding on Alabama #72"
    }
  ],
  "penalty_summary": {
    "home_team": {
      "total_penalties": 8,
      "penalty_yards": 65,
      "accepted_penalties": 7,
      "declined_penalties": 1
    },
    "away_team": {
      "total_penalties": 6,
      "penalty_yards": 45,
      "accepted_penalties": 6,
      "declined_penalties": 0
    }
  }
}
```

**Use Cases:**
- Penalty analysis
- Discipline tracking
- Game impact analysis
- Team comparison

**Cache TTL:** 5 minutes (completed games)

---

### Tool 25: `espn_ncaaf_timeouts`

**Purpose:** Get timeout usage and remaining timeouts for a game.

**Data Source:** Embedded in summary endpoint

**Data Structure:**
```json
{
  "event_id": "401282093",
  "timeouts": [
    {
      "team": "Alabama",
      "team_id": "2",
      "period": 2,
      "clock": "3:15",
      "timeout_type": "TEAM",
      "remaining": {
        "first_half": 2,
        "second_half": 3
      }
    }
  ],
  "timeout_summary": {
    "home_team": {
      "first_half_used": 1,
      "first_half_remaining": 2,
      "second_half_used": 2,
      "second_half_remaining": 1,
      "total_used": 3
    },
    "away_team": {
      "first_half_used": 0,
      "first_half_remaining": 3,
      "second_half_used": 1,
      "second_half_remaining": 2,
      "total_used": 1
    }
  }
}
```

**Use Cases:**
- Timeout strategy analysis
- Clock management
- End-of-game situations
- Coaching decisions

**Cache TTL:** 30 seconds (live games), 5 minutes (completed)

---

### Tool 26: `espn_ncaaf_venue_info`

**Purpose:** Get detailed venue/stadium information.

**Data Source:** Embedded in scoreboard/summary/team endpoints

**Data Structure:**
```json
{
  "venue_id": "3652",
  "venue_name": "Jordan-Hare Stadium",
  "city": "Auburn",
  "state": "AL",
  "capacity": 87451,
  "surface": "Grass",
  "roof_type": "Open",
  "time_zone": "America/Chicago",
  "elevation": 700,
  "coordinates": {
    "latitude": 32.5936,
    "longitude": -85.4956
  },
  "home_team": {
    "team_id": "130",
    "team_name": "Auburn Tigers"
  }
}
```

**Use Cases:**
- Venue analysis
- Home field advantage
- Weather impact
- Capacity and attendance

**Cache TTL:** 1 hour (static data)

---

### Tool 27: `espn_ncaaf_conference_info`

**Purpose:** Get detailed conference information and structure.

**Data Source:** Standings/teams endpoints

**Data Structure:**
```json
{
  "conference_id": "1",
  "conference_name": "SEC",
  "abbreviation": "SEC",
  "teams": [
    {
      "team_id": "2",
      "team_name": "Alabama Crimson Tide",
      "division": null
    }
  ],
  "divisions": null,
  "championship_game": {
    "date": "2025-12-06",
    "venue": "Mercedes-Benz Stadium",
    "format": "Top 2 teams"
  }
}
```

**Use Cases:**
- Conference structure
- Team membership
- Championship information
- Conference realignment tracking

**Cache TTL:** 1 hour (rarely changes)

---

## 📊 Data Embedded in Existing Endpoints

### Summary Endpoint - Additional Data Fields

The summary endpoint (`/summary?event={eventId}`) contains many data fields that can be extracted:

1. **`winprobability`** - Win probability array (Tool 16)
2. **`drives`** - Drive charts and summaries (Tool 17)
3. **`scoringPlays`** - Scoring summary (Tool 23)
4. **`penalties`** - Penalty information (Tool 24)
5. **`timeouts`** - Timeout usage (Tool 25)
6. **`commentary`** - Game commentary (optional)
7. **`videos`** - Video highlights (already covered in Tool 14)
8. **`articles`** - Related articles
9. **`notes`** - Game notes and context

### Boxscore Endpoint - Additional Data Fields

The boxscore section contains:

1. **Player statistics** - Detailed per-player stats (Tool 18)
2. **Team statistics** - Advanced team stats (Tool 19)
3. **Special teams** - Punting, kicking, returns
4. **Defensive statistics** - Sacks, tackles, interceptions
5. **Efficiency metrics** - Red zone, third down, etc.

### Scoreboard Endpoint - Additional Data Fields

1. **Line scores** - Quarter-by-quarter scores
2. **Records** - Team records (overall, conference, home/away)
3. **Venue information** - Stadium details (Tool 26)
4. **Conference information** - Conference game flags

---

## 🔍 Endpoints Needing Verification

### 1. Player Statistics Endpoint

**Potential Endpoint:**
```
GET /apis/site/v2/sports/football/college-football/athletes/{athleteId}/stats?season={season}
```

**Status:** ⚠️ Needs verification

**Alternative:** Extract from boxscore and aggregate across games

### 2. Game Predictions Endpoint

**Potential Endpoint:**
```
GET /apis/site/v2/sports/football/college-football/predictions?event={eventId}
```

**Status:** ⚠️ Needs verification

**Alternative:** May be embedded in summary or available via ESPN FPI

### 3. Win Probability Endpoint

**Potential Endpoint:**
```
GET /apis/site/v2/sports/football/college-football/events/{eventId}/winprobability
```

**Status:** ⚠️ Needs verification (likely embedded in summary)

### 4. Drive Charts Endpoint

**Potential Endpoint:**
```
GET /apis/site/v2/sports/football/college-football/events/{eventId}/drives
```

**Status:** ⚠️ Needs verification (likely embedded in summary)

---

## 🎯 Implementation Priority

### High Priority (Phase 3)
1. **Tool 16: `espn_ncaaf_win_probability`** - High value for betting intelligence
2. **Tool 17: `espn_ncaaf_drives`** - Critical for advanced analytics
3. **Tool 19: `espn_ncaaf_advanced_stats`** - Essential for comprehensive analysis
4. **Tool 23: `espn_ncaaf_scoring_summary`** - Important for game flow analysis

### Medium Priority (Phase 4)
5. **Tool 18: `espn_ncaaf_player_stats`** - Valuable for player analysis
6. **Tool 21: `espn_ncaaf_historical_games`** - Useful for historical context
7. **Tool 22: `espn_ncaaf_team_stats_season`** - Important for season analysis
8. **Tool 24: `espn_ncaaf_penalties`** - Good for discipline analysis

### Low Priority (Future)
9. **Tool 20: `espn_ncaaf_game_predictions`** - Needs endpoint verification
10. **Tool 25: `espn_ncaaf_timeouts`** - Nice to have
11. **Tool 26: `espn_ncaaf_venue_info`** - Can be extracted from existing tools
12. **Tool 27: `espn_ncaaf_conference_info`** - Can be extracted from standings

---

## 📝 Updated Tool Count

**Original Tools:** 14  
**Additional Tools Identified:** 12  
**Total Potential Tools:** 26

**Recommended Implementation:**
- **Phase 1-2:** Original 14 tools (as planned)
- **Phase 3:** Add 4 high-priority tools (16, 17, 19, 23)
- **Phase 4:** Add 4 medium-priority tools (18, 21, 22, 24)
- **Future:** Add remaining tools as needed

---

## 🔗 Integration with Existing Tools

### Enhanced `espn_ncaaf_game_summary`

The aggregator tool can now include:
- Win probability data
- Drive summaries
- Advanced statistics
- Scoring summary
- Penalty information

This makes `espn_ncaaf_game_summary` even more comprehensive.

---

## ⚠️ Considerations

### Data Availability
- Some data may only be available for completed games
- Live games may have incomplete data
- Historical games may have limited data

### API Stability
- Embedded data in summary endpoint is more stable
- Dedicated endpoints may need verification
- Some endpoints may be experimental

### Performance
- Extracting embedded data is efficient (single API call)
- Additional endpoints may require more API calls
- Cache appropriately based on data type

---

## 📚 References

- **PRD:** `PRD_ESPN_NCAAF_MCP_Server_v2.0.md`
- **Research Report:** `ESPN_NCAAF_API_RESEARCH_REPORT.md`
- **Implementation Plan:** `IMPLEMENTATION_PLAN.md`
- **ESPN API Community Docs:** https://github.com/pseudo-r/Public-ESPN-API

---

**Status:** ✅ Research Complete - Ready for Implementation Planning  
**Last Updated:** January 2025  
**Author:** Goldmann LLC

