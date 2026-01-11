# The Odds API Research Report

**Date:** January 2025  
**Purpose:** Research the-odds-api.com for integration into ESPN NFL MCP Server  
**Status:** ✅ Research Complete

---

## 📋 Overview

**The Odds API** (the-odds-api.com) is a commercial sports betting odds aggregation service that provides real-time and historical odds from multiple sportsbooks. It aggregates odds from major bookmakers and provides a unified API for accessing betting data.

**Key Features:**
- Real-time odds from multiple sportsbooks
- Historical odds data
- Multiple sports (NFL, NBA, MLB, NHL, etc.)
- Multiple markets (spreads, totals, moneylines, props)
- Multiple regions (us, uk, au, eu)
- Free tier available (500 requests/month)

---

## 🔑 Authentication

### API Key
- **Required:** Yes
- **Location:** Query parameter `apiKey` or header `x-api-key`
- **Registration:** https://the-odds-api.com/
- **Free Tier:** 500 requests/month
- **Paid Tiers:** Starting at $10/month for 10,000 requests

### Example:
```python
# Query parameter
https://api.the-odds-api.com/v4/sports/americanfootball_nfl/odds/?apiKey=YOUR_API_KEY

# Header (alternative)
headers = {"x-api-key": "YOUR_API_KEY"}
```

---

## 🌐 Base URLs

### Production API
- **Base URL:** `https://api.the-odds-api.com`
- **Version:** v4 (current)
- **Protocol:** HTTPS only

### Alternative Base URLs
- **Status/Health:** `https://the-odds-api.com/api-status`
- **Documentation:** `https://the-odds-api.com/liveapi/`

---

## 📊 Available Endpoints

### 1. **List Sports**
**Endpoint:** `GET /v4/sports/`

**Description:** Get list of available sports

**Parameters:**
- `apiKey` (required): Your API key

**Response:**
```json
[
  {
    "key": "americanfootball_nfl",
    "group": "American Football",
    "title": "NFL",
    "description": "US Football",
    "active": true,
    "has_outrights": false
  },
  ...
]
```

**Use Case:** Verify NFL is available, get sport key for other endpoints

---

### 2. **Get Odds (Real-time)**
**Endpoint:** `GET /v4/sports/{sport}/odds/`

**Description:** Get current odds for upcoming games

**Parameters:**
- `sport` (required): Sport key (e.g., `americanfootball_nfl`)
- `apiKey` (required): Your API key
- `regions` (optional): Comma-separated list (default: `us`)
  - Options: `us`, `uk`, `au`, `eu`
- `markets` (optional): Comma-separated list (default: `h2h,spreads,totals`)
  - Options: `h2h` (moneyline), `spreads`, `totals` (over/under), `outrights`
- `oddsFormat` (optional): `american` (default) or `decimal`
- `dateFormat` (optional): `iso` (default) or `unix`

**Example Request:**
```
GET /v4/sports/americanfootball_nfl/odds/?apiKey=YOUR_KEY&regions=us&markets=h2h,spreads,totals
```

**Response:**
```json
[
  {
    "id": "abc123",
    "sport_key": "americanfootball_nfl",
    "sport_title": "NFL",
    "commence_time": "2025-11-23T18:00:00Z",
    "home_team": "Chicago Bears",
    "away_team": "Pittsburgh Steelers",
    "bookmakers": [
      {
        "key": "draftkings",
        "title": "DraftKings",
        "last_update": "2025-11-23T12:00:00Z",
        "markets": [
          {
            "key": "h2h",
            "last_update": "2025-11-23T12:00:00Z",
            "outcomes": [
              {
                "name": "Chicago Bears",
                "price": -150
              },
              {
                "name": "Pittsburgh Steelers",
                "price": 130
              }
            ]
          },
          {
            "key": "spreads",
            "last_update": "2025-11-23T12:00:00Z",
            "outcomes": [
              {
                "name": "Chicago Bears",
                "point": -2.5,
                "price": -110
              },
              {
                "name": "Pittsburgh Steelers",
                "point": 2.5,
                "price": -110
              }
            ]
          },
          {
            "key": "totals",
            "last_update": "2025-11-23T12:00:00Z",
            "outcomes": [
              {
                "name": "Over",
                "point": 45.5,
                "price": -110
              },
              {
                "name": "Under",
                "point": 45.5,
                "price": -110
              }
            ]
          }
        ]
      },
      ...
    ]
  },
  ...
]
```

**Use Case:** Get current odds from multiple sportsbooks for NFL games

---

### 3. **Get Historical Odds**
**Endpoint:** `GET /v4/historical/sports/{sport}/odds/`

**Description:** Get odds for completed games (historical data)

**Parameters:**
- `sport` (required): Sport key
- `apiKey` (required): Your API key
- `eventIds` (optional): Comma-separated event IDs
- `commenceTimeFrom` (optional): ISO 8601 timestamp
- `commenceTimeTo` (optional): ISO 8601 timestamp
- `regions` (optional): Comma-separated regions
- `markets` (optional): Comma-separated markets
- `oddsFormat` (optional): `american` or `decimal`
- `dateFormat` (optional): `iso` or `unix`

**Use Case:** Analyze odds movement, compare closing lines, CLV analysis

---

### 4. **Get Event Odds (Specific Game)**
**Endpoint:** `GET /v4/sports/{sport}/events/{eventId}/odds/`

**Description:** Get odds for a specific game/event

**Parameters:**
- `sport` (required): Sport key
- `eventId` (required): Event ID from odds response
- `apiKey` (required): Your API key
- `regions` (optional): Comma-separated regions
- `markets` (optional): Comma-separated markets
- `oddsFormat` (optional): `american` or `decimal`

**Use Case:** Get detailed odds for a specific game

---

## 🏈 NFL-Specific Information

### Sport Key
- **Key:** `americanfootball_nfl`
- **Title:** "NFL"
- **Group:** "American Football"

### Available Markets
- **h2h** (Moneyline): Win/loss odds
- **spreads**: Point spreads
- **totals**: Over/under totals
- **props**: Player props (may vary by sportsbook)

### Available Regions
- **us**: US sportsbooks (DraftKings, FanDuel, BetMGM, etc.)
- **uk**: UK sportsbooks (Bet365, William Hill, etc.)
- **au**: Australian sportsbooks
- **eu**: European sportsbooks

### Supported Sportsbooks (US)
- DraftKings
- FanDuel
- BetMGM
- Caesars
- PointsBet
- BetRivers
- Unibet
- WynnBET
- And more...

---

## 📈 Rate Limits

### Free Tier
- **Monthly Requests:** 500
- **Rate Limit:** ~1 request/second (soft limit)
- **Historical Data:** Limited

### Paid Tiers
- **Starter:** $10/month - 10,000 requests
- **Professional:** $50/month - 50,000 requests
- **Enterprise:** Custom pricing

### Best Practices
- Cache responses (odds update every few minutes)
- Use appropriate TTL (5-10 minutes for live odds)
- Batch requests when possible
- Monitor usage via API status endpoint

---

## 🔄 Response Formats

### Odds Format
- **American:** `-150`, `+130` (default)
- **Decimal:** `1.67`, `2.30`

### Date Format
- **ISO 8601:** `2025-11-23T18:00:00Z` (default)
- **Unix:** `1732384800`

### Market Keys
- **h2h:** Moneyline/head-to-head
- **spreads:** Point spreads
- **totals:** Over/under totals
- **outrights:** Futures (championship winners, etc.)

---

## 🛠️ Integration Considerations

### 1. **API Key Management**
- Store API key in environment variable
- Never commit API key to repository
- Use `.env` file for local development
- Support multiple API keys for load balancing

### 2. **Caching Strategy**
- **Live Odds:** 5-10 minute TTL
- **Historical Odds:** 1 hour TTL
- **Sports List:** 24 hour TTL
- Use cache to minimize API calls (important for free tier)

### 3. **Error Handling**
- **401 Unauthorized:** Invalid API key
- **403 Forbidden:** Rate limit exceeded or account issue
- **429 Too Many Requests:** Rate limit hit
- **500 Server Error:** API issue (retry with backoff)

### 4. **Data Normalization**
- Convert American odds to decimal for consistency
- Normalize team names (may differ from ESPN)
- Handle missing markets gracefully
- Map sportsbook names to consistent format

### 5. **Cost Optimization**
- Cache aggressively
- Batch requests when possible
- Use historical data for analysis (cheaper)
- Monitor usage to avoid overage charges

---

## 📝 Proposed MCP Tools

### 1. **odds_list_sports**
Get list of available sports

**Parameters:**
- None (just API key)

**Returns:**
- List of sports with keys, titles, active status

---

### 2. **odds_get_nfl_odds**
Get current NFL odds from multiple sportsbooks

**Parameters:**
- `regions` (optional): Comma-separated regions (default: `us`)
- `markets` (optional): Comma-separated markets (default: `h2h,spreads,totals`)
- `oddsFormat` (optional): `american` or `decimal` (default: `american`)
- `dateFormat` (optional): `iso` or `unix` (default: `iso`)

**Returns:**
- Array of games with odds from multiple sportsbooks

---

### 3. **odds_get_event_odds**
Get odds for a specific NFL game

**Parameters:**
- `eventId` (required): Event ID
- `regions` (optional): Comma-separated regions
- `markets` (optional): Comma-separated markets
- `oddsFormat` (optional): `american` or `decimal`

**Returns:**
- Detailed odds for specific game from all sportsbooks

---

### 4. **odds_get_historical_odds**
Get historical odds for completed games

**Parameters:**
- `eventIds` (optional): Comma-separated event IDs
- `commenceTimeFrom` (optional): ISO 8601 timestamp
- `commenceTimeTo` (optional): ISO 8601 timestamp
- `regions` (optional): Comma-separated regions
- `markets` (optional): Comma-separated markets

**Returns:**
- Historical odds data for analysis

---

### 5. **odds_compare_sportsbooks**
Compare odds across sportsbooks for a game

**Parameters:**
- `eventId` (required): Event ID
- `market` (optional): Market type (default: `h2h`)

**Returns:**
- Comparison of odds from all sportsbooks

---

### 6. **odds_get_best_lines**
Find best odds (highest value) for a game

**Parameters:**
- `eventId` (required): Event ID
- `market` (optional): Market type (default: `h2h`)

**Returns:**
- Best odds for each outcome across all sportsbooks

---

## 🔗 Integration with ESPN NFL MCP

### Complementary Data
- **ESPN:** Game data, scores, stats, weather
- **The Odds API:** Betting odds from multiple sportsbooks

### Use Cases
1. **Compare ESPN odds with multiple sportsbooks**
2. **Find best lines across sportsbooks**
3. **Analyze odds movement (historical)**
4. **CLV analysis (closing line value)**
5. **Line shopping for best value**

### Data Mapping
- Map ESPN team names to The Odds API team names
- Map ESPN event IDs to The Odds API event IDs (may need manual mapping)
- Normalize odds formats (American ↔ Decimal)

---

## ⚠️ Legal & Compliance

### Terms of Service
- Commercial use requires paid plan
- Free tier for personal/non-commercial use
- Data cannot be resold
- Attribution may be required

### Betting Regulations
- Not responsible for gambling losses
- Users must comply with local gambling laws
- Data is for informational purposes only

---

## 📚 Resources

### Official Documentation
- **Website:** https://the-odds-api.com/
- **API Docs:** https://the-odds-api.com/liveapi/
- **Status:** https://the-odds-api.com/api-status

### Python Libraries
- **Official SDK:** Not available (REST API only)
- **Community Libraries:** Various unofficial wrappers

### Example Code
```python
import httpx

async def get_nfl_odds(api_key: str, regions: str = "us"):
    url = "https://api.the-odds-api.com/v4/sports/americanfootball_nfl/odds/"
    params = {
        "apiKey": api_key,
        "regions": regions,
        "markets": "h2h,spreads,totals",
        "oddsFormat": "american"
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        return response.json()
```

---

## ✅ Implementation Recommendations

### Phase 1: Basic Integration
1. Add API key configuration
2. Implement `odds_list_sports` tool
3. Implement `odds_get_nfl_odds` tool
4. Add caching (5-10 min TTL)

### Phase 2: Advanced Features
1. Implement `odds_get_event_odds` tool
2. Implement `odds_compare_sportsbooks` tool
3. Implement `odds_get_best_lines` tool
4. Add odds conversion utilities

### Phase 3: Historical Analysis
1. Implement `odds_get_historical_odds` tool
2. Add CLV analysis capabilities
3. Add odds movement tracking
4. Integrate with ESPN game data

---

## 🎯 Next Steps

1. **Get API Key:** Register at https://the-odds-api.com/
2. **Test Endpoints:** Verify API access and response formats
3. **Design Schema:** Create Pydantic models for responses
4. **Implement Tools:** Build MCP tools following ESPN NFL pattern
5. **Add Caching:** Implement aggressive caching for cost optimization
6. **Documentation:** Update README with The Odds API tools

---

**Status:** ✅ Research Complete - Ready for Implementation

