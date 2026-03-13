import json
import os
from typing import Optional

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "flights.json")


def _load_flights() -> dict:
    with open(DATA_PATH) as f:
        return json.load(f)


def search_flights(
    origin: str,
    destination: str,
    date: str,
    cabin_class: Optional[str] = "economy",
) -> dict:
    """
    Search for available flights between two airports.

    Args:
        origin: IATA code of departure airport (e.g. 'JFK', 'LAX')
        destination: IATA code of arrival airport (e.g. 'LHR', 'NRT')
        date: Travel date in YYYY-MM-DD format
        cabin_class: One of 'economy', 'premium_economy', 'business', 'first'

    Returns:
        Dictionary with matched flights and pricing for the requested cabin class.
    """
    cabin_class = cabin_class.lower().replace(" ", "_")
    valid_cabins = {"economy", "premium_economy", "business", "first"}
    if cabin_class not in valid_cabins:
        return {
            "error": f"Invalid cabin class '{cabin_class}'. Choose from: {', '.join(valid_cabins)}"
        }

    data = _load_flights()
    origin = origin.upper()
    destination = destination.upper()

    matched_route = next(
        (
            r
            for r in data["routes"]
            if r["origin"] == origin and r["destination"] == destination
        ),
        None,
    )

    if not matched_route:
        return {
            "origin": origin,
            "destination": destination,
            "date": date,
            "flights": [],
            "message": f"No direct flights found from {origin} to {destination}. "
                       "Try checking major hub connections.",
        }

    results = []
    for flight in matched_route["flights"]:
        price = flight["cabin_classes"].get(cabin_class)
        results.append(
            {
                "flight_number": flight["flight_number"],
                "airline": flight["airline"],
                "departure": flight["departure"],
                "arrival": flight["arrival"],
                "duration_hrs": flight["duration_hrs"],
                "stops": flight["stops"],
                "aircraft": flight["aircraft"],
                "cabin_class": cabin_class.replace("_", " ").title(),
                "price_usd": price,
                "date": date,
            }
        )

    # Sort by price ascending
    results.sort(key=lambda x: x["price_usd"])

    return {
        "origin": origin,
        "destination": destination,
        "date": date,
        "cabin_class": cabin_class.replace("_", " ").title(),
        "flights_found": len(results),
        "flights": results,
        "note": "Prices are indicative. Book directly with airline for real-time availability.",
    }
