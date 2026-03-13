"""
Travel MCP Server
=================
A Model Context Protocol server exposing travel planning tools:
  - Flight search
  - Hotel search
  - Visa requirements
  - Local attractions
  - Currency conversion
  - Weather forecast

Compatible with Claude Desktop, any MCP client, and LangGraph tool-calling agents.

Usage:
  python server.py                  # stdio transport (Claude Desktop)
  python server.py --transport sse  # SSE transport (web clients / LangGraph)
"""

import argparse
from mcp.server.fastmcp import FastMCP
from tools import (
    search_flights,
    search_hotels,
    check_visa_requirements,
    get_local_attractions,
    convert_currency,
    get_weather,
)

# ── Server init ────────────────────────────────────────────────────────────────

mcp = FastMCP(
    name="travel-mcp-server",
    instructions=(
        "You are a travel planning assistant with access to real-time tools for "
        "flights, hotels, visa requirements, local attractions, currency conversion, "
        "and weather forecasts. Always call the appropriate tool before answering "
        "travel-related questions. Surface insider tips from attraction data and "
        "highlight cancellation policies from hotel results."
    ),
)

# ── Tool registrations ─────────────────────────────────────────────────────────

@mcp.tool()
def tool_search_flights(
    origin: str,
    destination: str,
    date: str,
    cabin_class: str = "economy",
) -> dict:
    """
    Search for available flights between two airports.

    Args:
        origin: IATA airport code for departure (e.g. 'JFK', 'LAX', 'ORD', 'SFO')
        destination: IATA airport code for arrival (e.g. 'LHR', 'NRT', 'CDG', 'DXB')
        date: Travel date in YYYY-MM-DD format
        cabin_class: Cabin class — 'economy', 'premium_economy', 'business', or 'first'

    Returns:
        Available flights sorted by price with airline, schedule, and fare details.
    """
    return search_flights(origin, destination, date, cabin_class)


@mcp.tool()
def tool_search_hotels(
    city: str,
    checkin: str,
    checkout: str,
    budget_per_night_usd: int = None,
    min_stars: int = None,
) -> dict:
    """
    Search for hotels in a destination city.

    Args:
        city: City name — 'london', 'tokyo', 'paris', or 'dubai'
        checkin: Check-in date in YYYY-MM-DD format
        checkout: Check-out date in YYYY-MM-DD format
        budget_per_night_usd: Max price per night in USD (optional)
        min_stars: Minimum hotel star rating 1–5 (optional)

    Returns:
        Hotels sorted by guest rating with pricing, amenities, and cancellation policies.
    """
    return search_hotels(city, checkin, checkout, budget_per_night_usd, min_stars)


@mcp.tool()
def tool_check_visa_requirements(
    passport_country: str,
    destination: str,
) -> dict:
    """
    Check visa requirements for a traveler based on their passport and destination.

    Args:
        passport_country: ISO country code of the traveler's passport (e.g. 'US', 'IN', 'GB')
        destination: ISO country code or name of destination (e.g. 'UK', 'JP', 'FR', 'UAE')

    Returns:
        Visa requirement type, max stay duration, processing time, and important notes.
    """
    return check_visa_requirements(passport_country, destination)


@mcp.tool()
def tool_get_local_attractions(
    city: str,
    category: str = None,
    max_results: int = 10,
) -> dict:
    """
    Get top local attractions, experiences, and food spots for a destination city.

    Args:
        city: City name — 'london', 'tokyo', or 'paris'
        category: Filter by 'culture', 'food', or 'outdoor'. Returns all if not set.
        max_results: Max number of results to return (default: 10)

    Returns:
        Attractions with entry fees, visit duration, ratings, and insider tips.
    """
    return get_local_attractions(city, category, max_results)


@mcp.tool()
def tool_convert_currency(
    amount: float,
    from_currency: str,
    to_currency: str,
) -> dict:
    """
    Convert an amount from one currency to another.

    Args:
        amount: Amount to convert (must be positive)
        from_currency: Source currency ISO code (e.g. 'USD', 'EUR', 'GBP', 'INR')
        to_currency: Target currency ISO code (e.g. 'JPY', 'AED', 'THB', 'KRW')

    Returns:
        Converted amount, exchange rate, and formatted output in both currencies.
    """
    return convert_currency(amount, from_currency, to_currency)


@mcp.tool()
def tool_get_weather(
    city: str,
    date: str = None,
) -> dict:
    """
    Get current weather or 7-day forecast for a destination city.

    Args:
        city: City name (e.g. 'London', 'Tokyo', 'Paris', 'Dubai', 'New York')
        date: Optional forecast date in YYYY-MM-DD format. Returns current weather if omitted.

    Returns:
        Temperature (°C and °F), conditions, precipitation, wind speed, and packing tips.
    """
    return get_weather(city, date)


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Travel MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse"],
        default="stdio",
        help="Transport mode: 'stdio' for Claude Desktop, 'sse' for web/LangGraph clients",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for SSE transport (default: 8000)",
    )
    args = parser.parse_args()

    if args.transport == "sse":
        print(f"🚀 Travel MCP Server running on http://localhost:{args.port}/sse")
        mcp.run(transport="sse", port=args.port)
    else:
        mcp.run(transport="stdio")
