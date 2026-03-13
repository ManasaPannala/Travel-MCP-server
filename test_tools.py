"""
Unit tests for travel-mcp-server tools.
Run: pytest tests/ -v
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import (
    search_flights,
    search_hotels,
    check_visa_requirements,
    get_local_attractions,
    convert_currency,
)


# ── Flight Search ──────────────────────────────────────────────────────────────

class TestFlightSearch:
    def test_valid_route_economy(self):
        result = search_flights("JFK", "LHR", "2025-09-15", "economy")
        assert result["flights_found"] > 0
        assert result["origin"] == "JFK"
        assert result["destination"] == "LHR"
        for flight in result["flights"]:
            assert "price_usd" in flight
            assert flight["cabin_class"] == "Economy"

    def test_valid_route_business(self):
        result = search_flights("LAX", "NRT", "2025-10-01", "business")
        assert result["flights_found"] > 0
        for flight in result["flights"]:
            assert flight["price_usd"] > 1000  # Business should cost more than $1k

    def test_flights_sorted_by_price(self):
        result = search_flights("JFK", "LHR", "2025-09-15", "economy")
        prices = [f["price_usd"] for f in result["flights"]]
        assert prices == sorted(prices)

    def test_unknown_route(self):
        result = search_flights("AAA", "BBB", "2025-09-15")
        assert result["flights_found"] == 0 if "flights_found" in result else "message" in result

    def test_invalid_cabin_class(self):
        result = search_flights("JFK", "LHR", "2025-09-15", "executive")
        assert "error" in result

    def test_case_insensitive_airports(self):
        result = search_flights("jfk", "lhr", "2025-09-15")
        assert result["origin"] == "JFK"
        assert result["destination"] == "LHR"


# ── Hotel Search ───────────────────────────────────────────────────────────────

class TestHotelSearch:
    def test_valid_city(self):
        result = search_hotels("london", "2025-09-15", "2025-09-18")
        assert result["nights"] == 3
        assert result["hotels_found"] > 0

    def test_budget_filter(self):
        result = search_hotels("london", "2025-09-15", "2025-09-18", budget_per_night_usd=200)
        for hotel in result["hotels"]:
            assert hotel["price_per_night_usd"] <= 200

    def test_star_filter(self):
        result = search_hotels("tokyo", "2025-09-15", "2025-09-17", min_stars=5)
        for hotel in result["hotels"]:
            assert hotel["stars"] >= 5

    def test_total_cost_calculation(self):
        result = search_hotels("paris", "2025-09-15", "2025-09-18")
        for hotel in result["hotels"]:
            assert hotel["total_cost_usd"] == hotel["price_per_night_usd"] * 3

    def test_hotels_sorted_by_rating(self):
        result = search_hotels("london", "2025-09-15", "2025-09-18")
        ratings = [h["rating"] for h in result["hotels"]]
        assert ratings == sorted(ratings, reverse=True)

    def test_unknown_city(self):
        result = search_hotels("atlantis", "2025-09-15", "2025-09-18")
        assert result["hotels_found"] == 0 or "message" in result

    def test_invalid_date_order(self):
        result = search_hotels("london", "2025-09-18", "2025-09-15")
        assert "error" in result


# ── Visa Checker ───────────────────────────────────────────────────────────────

class TestVisaChecker:
    def test_us_to_uk_no_visa(self):
        result = check_visa_requirements("US", "UK")
        assert result["visa_required"] is False
        assert "ETA" in result["important_notes"]

    def test_indian_to_uk_visa_required(self):
        result = check_visa_requirements("IN", "UK")
        assert result["visa_required"] is True

    def test_us_to_japan_no_visa(self):
        result = check_visa_requirements("US", "JP")
        assert result["visa_required"] is False
        assert result["max_stay_days"] == 90

    def test_country_name_alias(self):
        result = check_visa_requirements("US", "JAPAN")
        assert "visa_required" in result
        assert result["visa_required"] is False

    def test_unknown_combination(self):
        result = check_visa_requirements("ZZ", "QQ")
        assert "status" in result or "message" in result


# ── Attractions ────────────────────────────────────────────────────────────────

class TestAttractions:
    def test_all_categories(self):
        result = get_local_attractions("london")
        assert result["attractions_found"] > 0
        categories = {a["category"] for a in result["attractions"]}
        assert len(categories) > 1

    def test_category_filter_culture(self):
        result = get_local_attractions("tokyo", category="culture")
        for attraction in result["attractions"]:
            assert attraction["category"] == "Culture"

    def test_category_filter_food(self):
        result = get_local_attractions("paris", category="food")
        for attraction in result["attractions"]:
            assert attraction["category"] == "Food"

    def test_max_results(self):
        result = get_local_attractions("london", max_results=2)
        assert len(result["attractions"]) <= 2

    def test_sorted_by_rating(self):
        result = get_local_attractions("london")
        ratings = [a["rating"] for a in result["attractions"]]
        assert ratings == sorted(ratings, reverse=True)

    def test_invalid_category(self):
        result = get_local_attractions("london", category="nightlife")
        assert "error" in result

    def test_unknown_city(self):
        result = get_local_attractions("mordor")
        assert result["attractions_found"] == 0 or "message" in result


# ── Currency Converter ─────────────────────────────────────────────────────────

class TestCurrencyConverter:
    def test_usd_to_eur(self):
        result = convert_currency(100, "USD", "EUR")
        assert result["output"]["amount"] > 0
        assert result["output"]["currency"] == "EUR"
        assert result["input"]["amount"] == 100

    def test_usd_to_jpy_large_rate(self):
        result = convert_currency(1, "USD", "JPY")
        assert result["output"]["amount"] > 100  # JPY is always much larger than USD

    def test_same_currency(self):
        result = convert_currency(500, "USD", "USD")
        assert result["output"]["amount"] == 500.0

    def test_invalid_from_currency(self):
        result = convert_currency(100, "XYZ", "USD")
        assert "error" in result

    def test_invalid_to_currency(self):
        result = convert_currency(100, "USD", "XYZ")
        assert "error" in result

    def test_negative_amount(self):
        result = convert_currency(-50, "USD", "EUR")
        assert "error" in result

    def test_exchange_rate_present(self):
        result = convert_currency(100, "GBP", "JPY")
        assert "exchange_rate" in result
        assert result["exchange_rate"] > 0
