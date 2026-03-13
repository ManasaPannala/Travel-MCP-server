import json
import os
from typing import Optional

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "attractions.json")


def _load_attractions() -> dict:
    with open(DATA_PATH) as f:
        return json.load(f)


def get_local_attractions(
    city: str,
    category: Optional[str] = None,
    max_results: Optional[int] = 10,
) -> dict:
    """
    Get top local attractions and experiences for a destination city.

    Args:
        city: City name (e.g. 'london', 'tokyo', 'paris')
        category: Filter by category — one of 'culture', 'food', 'outdoor'.
                  Returns all categories if not specified.
        max_results: Maximum number of attractions to return (default: 10)

    Returns:
        List of attractions with entry fees, duration, ratings, and insider tips.
    """
    data = _load_attractions()
    city_key = city.lower().strip()

    if city_key not in data["attractions"]:
        available = ", ".join(data["attractions"].keys())
        return {
            "city": city,
            "attractions_found": 0,
            "attractions": [],
            "message": f"No attraction data for '{city}'. Available: {available}",
        }

    city_data = data["attractions"][city_key]

    valid_categories = {"culture", "food", "outdoor"}

    if category:
        cat_key = category.lower().strip()
        if cat_key not in valid_categories:
            return {
                "error": f"Invalid category '{category}'. Choose from: {', '.join(valid_categories)}"
            }
        categories_to_fetch = [cat_key]
    else:
        categories_to_fetch = list(valid_categories)

    results = []
    for cat in categories_to_fetch:
        if cat in city_data:
            for attraction in city_data[cat]:
                results.append(
                    {
                        **attraction,
                        "category": cat.title(),
                    }
                )

    # Sort by rating descending
    results.sort(key=lambda x: x["rating"], reverse=True)
    results = results[:max_results]

    return {
        "city": city.title(),
        "category_filter": category.title() if category else "All",
        "attractions_found": len(results),
        "attractions": results,
    }
