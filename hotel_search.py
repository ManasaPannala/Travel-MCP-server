import json
import os
from typing import Optional

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "hotels.json")


def _load_hotels() -> dict:
    with open(DATA_PATH) as f:
        return json.load(f)


def search_hotels(
    city: str,
    checkin: str,
    checkout: str,
    budget_per_night_usd: Optional[int] = None,
    min_stars: Optional[int] = None,
) -> dict:
    """
    Search for hotels in a city with optional budget and star rating filters.

    Args:
        city: City name (e.g. 'london', 'tokyo', 'paris', 'dubai')
        checkin: Check-in date in YYYY-MM-DD format
        checkout: Check-out date in YYYY-MM-DD format
        budget_per_night_usd: Maximum price per night in USD (optional)
        min_stars: Minimum star rating 1-5 (optional)

    Returns:
        List of matching hotels sorted by rating.
    """
    data = _load_hotels()
    city_key = city.lower().strip()

    if city_key not in data["cities"]:
        available = ", ".join(data["cities"].keys())
        return {
            "city": city,
            "hotels_found": 0,
            "hotels": [],
            "message": f"No hotel data found for '{city}'. Available cities: {available}",
        }

    # Calculate number of nights
    from datetime import datetime
    try:
        nights = (
            datetime.strptime(checkout, "%Y-%m-%d")
            - datetime.strptime(checkin, "%Y-%m-%d")
        ).days
        if nights <= 0:
            return {"error": "Checkout date must be after check-in date."}
    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}

    hotels = data["cities"][city_key]

    # Apply filters
    filtered = hotels
    if budget_per_night_usd is not None:
        filtered = [h for h in filtered if h["price_per_night"] <= budget_per_night_usd]
    if min_stars is not None:
        filtered = [h for h in filtered if h["stars"] >= min_stars]

    # Sort by rating descending
    filtered.sort(key=lambda h: h["rating"], reverse=True)

    results = []
    for h in filtered:
        results.append(
            {
                "name": h["name"],
                "stars": h["stars"],
                "neighborhood": h["neighborhood"],
                "price_per_night_usd": h["price_per_night"],
                "total_cost_usd": h["price_per_night"] * nights,
                "nights": nights,
                "rating": h["rating"],
                "reviews": h["reviews"],
                "amenities": h["amenities"],
                "cancellation_policy": h["cancellation"],
            }
        )

    return {
        "city": city.title(),
        "checkin": checkin,
        "checkout": checkout,
        "nights": nights,
        "hotels_found": len(results),
        "hotels": results,
        "filters_applied": {
            "max_budget_per_night": budget_per_night_usd,
            "min_stars": min_stars,
        },
    }
