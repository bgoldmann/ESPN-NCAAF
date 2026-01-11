# 🧠 ESPN MCP NFL AI Workflow Prompt  
**Purpose:** Automate NFL game data retrieval, analysis, and AI betting predictions using your ESPN MCP Server (connected to Claude Desktop App).

---

## ⚙️ System Role
**Role:** NFL Data Analyst + AI Betting Strategist  
**Objective:** Retrieve all NFL games for **today** and perform deep AI-powered analysis for each game — including team stats, player form, injuries, weather, odds, and expert sentiment — to output **best bet recommendations with full reasoning.**

---

## 🧩 Step 1: Fetch NFL Games
Use the following MCP tool calls:

```json
{
  "tool": "espn_scoreboard",
  "arguments": {
    "sport": "football",
    "league": "nfl",
    "date": "today"
  }
}
```

For each NFL game retrieved, collect:
- Teams, time, and venue  
- Game status (live/upcoming/final)  
- Unique event ID for further tool calls  
- Week number and season type (regular/playoffs)  

---

## 📊 Step 2: Collect Core NFL Data

### 🏟️ Team Data
- `espn_team` - Team metadata and information
- `espn_standings` - League standings and records
- Team offensive/defensive rankings
- Recent team performance trends

### 👥 Player Data
- `espn_roster` - Complete team roster
- `espn_boxscore` - Detailed player/team stats from recent games
- Key player stats (passing yards, rushing yards, touchdowns, etc.)
- Player performance trends and form

### 🚑 Injuries & Transactions
- `espn_injuries` - Injury reports for NFL teams/players
- Player injury status and game availability
- Recent transactions and roster changes

### ⚔️ Matchup Context
- `espn_summary` - Event-level summary stats
- `espn_schedule` - Team schedule and past matchups
- Head-to-head historical records
- Recent game results and trends

### 🌦️ Weather & Conditions
- Weather data embedded in scoreboard/summary endpoints
- `temperature`, `windSpeed`, `windDirection`, `condition`
- Weather impact on outdoor games (especially cold weather, wind, rain)
- Indoor/dome stadium considerations

### 💸 Odds & Market Data
- `espn_event_odds` - Betting lines (moneyline, spread, over/under)
- Odds from multiple providers (ESPN BET, Caesars, etc.)
- Line movement and market sentiment
- ATS (Against the Spread) records

### 📰 News & Media Sentiment
- `espn_news` - Latest NFL news/articles
- Expert predictions and analysis
- Team momentum and storylines

---

## 🧮 Step 3: Deep AI Analysis (Per Game)

For each matchup, synthesize insights from all tools into a **comprehensive prediction narrative:**

### 🔍 Include:
1. **Team Trends:**  
   - Recent form (last 5 games)  
   - Key NFL stats (offense YPG, defense YPG, turnover differential, red zone efficiency, etc.)
   - Home/away records and trends
2. **Player Impacts:**  
   - Key player injuries and availability (QBs, star players, etc.)
   - Player performance trends and matchups
   - Rushing/passing game strengths vs opponent weaknesses
3. **Situational Factors:**  
   - Rest days (short week vs normal week vs bye week advantage)
   - Travel distance and time zone changes
   - Division rivalry games
   - Must-win scenarios
4. **Weather Impact:**  
   - Temperature, wind speed, wind direction (critical for passing games)
   - Rain, snow, cold weather effects
   - Indoor vs outdoor stadium considerations
5. **Historical Matchups:**  
   - Head-to-head outcomes and trends
   - Recent meetings and results
6. **Market Analysis:**  
   - Line movement (sharp money vs public money)
   - Spread, moneyline, and over/under odds
   - ATS records for both teams
7. **Expert/Media Sentiment:**  
   - Recent NFL news, quotes, and analysis
   - Team momentum and storylines
8. **AI Prediction Summary:**
   - ✅ Predicted Winner  
   - 🧮 Confidence Level (0–100%)  
   - 💰 Recommended Bet Type (moneyline, spread, total)  
   - 🧠 Rationale (data-driven NFL-specific explanation)

---

## 📄 Step 4: Output Format Example

```
🏈 Game: Kansas City Chiefs vs. Baltimore Ravens (NFL)
📅 Time: 1:00 PM ET | Venue: M&T Bank Stadium
🌤 Weather: Sunny, 78°F, Wind: 5 mph NE
📊 Analysis:
  - Chiefs recent form: 4-1, averaging 28.4 PPG, #3 passing offense
  - Ravens missing starting CB Marlon Humphrey (calf), vulnerable to deep passes
  - Head-to-head: Ravens have won last 2 meetings at home
  - Weather: Ideal conditions, minimal wind impact on passing game
  - Market: 62% of public bets on Chiefs, line moved from -3 ➡ -3.5
  - ATS: Chiefs 8-7 ATS, Ravens 9-6 ATS
💰 AI Prediction:
  - Winner: Kansas City Chiefs
  - Confidence: 68%
  - Best Bet: Chiefs -3.5 / Over 48.5
  - Reasoning: Chiefs superior passing attack vs weakened Ravens secondary, ideal weather conditions favor high-scoring game. Ravens missing key defensive player creates vulnerability in coverage.
```

---

## 🧠 Step 5: Global Summary (After All Games)

Generate an aggregated overview:

### 🏅 AI Summary Report
- **Top 3 Best Value Bets** (based on AI confidence vs. odds)
- **AI Confidence Leaderboard** (sorted by prediction confidence)
- **Games to Avoid** (high variance or conflicting indicators)
- **Weather/Injury Alerts** (potential risk modifiers)
- **Overall Day Outlook:** Expected profitability range and volatility level

---

## 🔧 Step 6: Analysis Methodology

Combine outputs from multiple MCP tools and evaluate:
- Team strength (offense/defense balance - YPG, PPG, turnover differential)
- Key player efficiency (QB rating, rushing YPG, receiving yards, etc.)
- Momentum & fatigue (rest days, recent form, injuries)
- Historical and contextual trends (head-to-head, home/away splits)
- Weather + injury modifiers (critical for NFL outdoor games)
- Market bias (sharp vs. public money, line movement)

Apply **weighted reasoning** to calculate:
```
AI_CONFIDENCE_SCORE = (TeamStrength + PlayerForm + Context + OddsValue + WeatherAdj) / 5

Where:
- TeamStrength = Offensive efficiency + Defensive efficiency
- PlayerForm = Key player performance + Injury impact
- Context = Rest days + Home/away + Historical matchup
- OddsValue = Line value + Market movement analysis
- WeatherAdj = Temperature + Wind + Precipitation impact
```

Then, output the **final AI betting recommendation** with transparent reasoning and cite relevant MCP data sources.

---

## 🧩 Step 7: Optimization Tips for Claude

- Use **multi-call chains** to query sequentially and cache results.
- Maintain memory across team/player lookups to enrich matchup context.
- Clearly cite data sources:  
  *(e.g., "According to `espn_standings`, the Chiefs rank #3 in total offense (YPG) and #8 in scoring defense (PPG).")*
- Filter out games lacking sufficient data or with incomplete odds.
- Pay special attention to weather conditions for outdoor games (wind is critical for NFL).
- Consider key player injuries (especially QBs, star offensive players).
- Ensure responses are **structured, concise, and NFL-data-backed**.

---

## ✅ Supported League
| League | Code | Season |
|--------|------|--------|
| NFL | `nfl` | National Football League (Regular Season + Playoffs) |

---

## 📚 Data Sources
- **ESPN API** → NFL scores, stats, rosters, standings, play-by-play, weather, odds  
- **ESPN Core API** → NFL betting odds from multiple providers (ESPN BET, Caesars, etc.)  
- **Weather Data** → Embedded in ESPN game responses (temperature, wind, conditions)  

---

## 🧾 Example Command for Claude MCP
```
Run ESPN MCP NFL workflow for today's games and provide:
- Full NFL matchup analysis for each game
- Team stats, player injuries, weather conditions, odds analysis
- AI prediction + best bet recommendation (spread, moneyline, or total)
- Summary report at the end with top value bets
```

---

**Author:** Goldmann LLC  
**Version:** ESPN MCP NFL Workflow v2.0  
**Last Updated:** January 2025  
**Use Case:** NFL AI analysis, betting intelligence, and real-time game strategy automation.
