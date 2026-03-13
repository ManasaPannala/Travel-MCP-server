# ✈️ travel-mcp-server

A **Model Context Protocol (MCP) server** that exposes six travel planning tools to any MCP-compatible client — Claude Desktop, LangGraph agents, or custom AI workflows.

Built with [FastMCP](https://github.com/jlowin/fastmcp) · Python 3.12 · Zero external API keys required to run.

---

## Architecture

```mermaid
graph TD
    A[MCP Client<br/>Claude Desktop / LangGraph Agent] -->|MCP Protocol| B[travel-mcp-server]

    B --> C[tool_search_flights]
    B --> D[tool_search_hotels]
    B --> E[tool_check_visa_requirements]
    B --> F[tool_get_local_attractions]
    B --> G[tool_convert_currency]
    B --> H[tool_get_weather]

    C --> I[(flights.json<br/>Mock flight data)]
    D --> J[(hotels.json<br/>Mock hotel data)]
    E --> K[(visa_requirements.json<br/>Entry rules by passport)]
    F --> L[(attractions.json<br/>Curated city guides)]
    G --> M[(currencies.json<br/>Exchange rates)]
    H --> N[Open-Meteo API<br/>Free, no key needed]

    style B fill:#1e3a5f,color:#fff
    style A fill:#2d6a4f,color:#fff
    style N fill:#6b3fa0,color:#fff
```

### Transport Modes

```mermaid
graph LR
    subgraph stdio["stdio (Claude Desktop)"]
        CD[Claude Desktop] -->|stdin/stdout| S1[server.py]
    end

    subgraph sse["SSE (Web / LangGraph)"]
        LA[LangGraph Agent] -->|HTTP SSE| S2[server.py :8000/sse]
        WC[Web Client] -->|HTTP SSE| S2
    end
```

---

## Tools

| Tool | Description | Key Parameters |
|------|-------------|----------------|
| `tool_search_flights` | Find flights between airports | `origin`, `destination`, `date`, `cabin_class` |
| `tool_search_hotels` | Search hotels with filters | `city`, `checkin`, `checkout`, `budget_per_night_usd`, `min_stars` |
| `tool_check_visa_requirements` | Visa rules by passport + destination | `passport_country`, `destination` |
| `tool_get_local_attractions` | Top attractions, food spots, outdoor | `city`, `category`, `max_results` |
| `tool_convert_currency` | Currency conversion with live rates | `amount`, `from_currency`, `to_currency` |
| `tool_get_weather` | Current weather or 7-day forecast | `city`, `date` |

---

## Quick Start

### Prerequisites

- Python 3.12+
- pip

### 1. Clone & install

```bash
git clone https://github.com/YOUR_USERNAME/travel-mcp-server.git
cd travel-mcp-server
pip install -r requirements.txt
```

### 2. Run (stdio — for Claude Desktop)

```bash
python server.py
```

### 3. Run (SSE — for LangGraph agents / web clients)

```bash
python server.py --transport sse --port 8000
# Server available at: http://localhost:8000/sse
```

### 4. Docker

```bash
docker build -t travel-mcp-server .
docker run -p 8000:8000 travel-mcp-server
```

---

## Claude Desktop Integration

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "travel-mcp-server": {
      "command": "python",
      "args": ["/absolute/path/to/travel-mcp-server/server.py"]
    }
  }
}
```

Config file location:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

After restarting Claude Desktop, you'll see the travel tools available in the tools panel.

---

## LangGraph Integration

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

async with MultiServerMCPClient({
    "travel": {
        "url": "http://localhost:8000/sse",
        "transport": "sse",
    }
}) as client:
    tools = await client.get_tools()
    agent = create_react_agent("claude-3-5-sonnet-20241022", tools)
    result = await agent.ainvoke({
        "messages": [{"role": "user", "content": "Find me flights from JFK to LHR next Friday in business class"}]
    })
```

---

## Example Tool Calls

### Search flights
```python
tool_search_flights(origin="JFK", destination="LHR", date="2025-09-15", cabin_class="business")
```
```json
{
  "origin": "JFK",
  "destination": "LHR",
  "flights_found": 2,
  "flights": [
    {
      "flight_number": "AA 100",
      "airline": "American Airlines",
      "departure": "11:00",
      "price_usd": 3500,
      "cabin_class": "Business"
    }
  ]
}
```

### Check visa requirements
```python
tool_check_visa_requirements(passport_country="IN", destination="UK")
```
```json
{
  "visa_required": true,
  "entry_type": "Standard Visitor Visa",
  "max_stay_days": 180,
  "processing_time": "15 business days (standard), 5 days (priority)"
}
```

### Get weather with packing tips
```python
tool_get_weather(city="Tokyo", date="2025-09-20")
```
```json
{
  "condition": "Partly cloudy",
  "temperature_c": {"high": 27, "low": 21},
  "packing_suggestions": ["Light, breathable clothing", "Sunscreen advised"]
}
```

---

## Running Tests

```bash
pytest tests/ -v
```

```
tests/test_tools.py::TestFlightSearch::test_valid_route_economy PASSED
tests/test_tools.py::TestFlightSearch::test_flights_sorted_by_price PASSED
tests/test_tools.py::TestHotelSearch::test_budget_filter PASSED
tests/test_tools.py::TestVisaChecker::test_us_to_uk_no_visa PASSED
tests/test_tools.py::TestCurrencyConverter::test_usd_to_jpy_large_rate PASSED
...
```

---

## Project Structure

```
travel-mcp-server/
├── server.py                    # FastMCP server + tool registration
├── tools/
│   ├── __init__.py
│   ├── flight_search.py         # Flight lookup tool
│   ├── hotel_search.py          # Hotel search + filter tool
│   ├── visa_checker.py          # Visa requirement lookup
│   ├── attractions.py           # Local attractions + insider tips
│   ├── currency_converter.py    # Currency conversion
│   └── weather.py               # Weather via Open-Meteo API
├── data/
│   ├── flights.json             # Mock flight route data
│   ├── hotels.json              # Mock hotel inventory
│   ├── visa_requirements.json   # Visa rules dataset
│   ├── attractions.json         # Curated city attraction data
│   └── currencies.json          # Exchange rate snapshot
├── tests/
│   └── test_tools.py            # Pytest unit tests (30+ test cases)
├── Dockerfile
├── requirements.txt
└── claude_desktop_config.example.json
```

---

## Extending the Server

Adding a new tool takes ~15 lines:

```python
# 1. Create tools/my_new_tool.py with your function
# 2. Import it in tools/__init__.py
# 3. Register it in server.py:

@mcp.tool()
def tool_my_new_tool(param: str) -> dict:
    """Description of what this tool does."""
    return my_new_tool(param)
```

---

## Roadmap

- [ ] Add Google Flights / Skyscanner live API integration
- [ ] Expand visa dataset to 50+ country pairs
- [ ] Add packing list generator tool
- [ ] Add travel insurance comparison tool
- [ ] Connect to `travel-planner-agent` (LangGraph multi-agent, separate repo)

---

## Related Projects

- [`travel-planner-agent`](../travel-planner-agent) — LangGraph multi-agent that uses this MCP server as its tool layer
- [`travel-rag-api`](../travel-rag-api) — RAG pipeline over travel advisories and visa guides

---

## License

MIT
