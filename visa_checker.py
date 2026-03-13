import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "visa_requirements.json")


def _load_visa_data() -> dict:
    with open(DATA_PATH) as f:
        return json.load(f)


def check_visa_requirements(passport_country: str, destination: str) -> dict:
    """
    Check visa requirements for a passport holder traveling to a destination country.

    Args:
        passport_country: 2-letter ISO country code of passport (e.g. 'US', 'IN', 'GB')
        destination: 2-letter ISO country code or country name of destination
                     (e.g. 'UK', 'JP', 'FR', 'UAE')

    Returns:
        Visa requirement details including entry type, max stay, processing time, and notes.
    """
    # Normalize country name aliases
    country_aliases = {
        "JP": "Japan",
        "NRT": "Japan",
        "TYO": "Japan",
        "FR": "France",
        "CDG": "France",
        "PAR": "France",
        "GB": "UK",
        "LHR": "UK",
        "LON": "UK",
        "ENGLAND": "UK",
        "BRITAIN": "UK",
        "UNITED KINGDOM": "UK",
        "AE": "UAE",
        "DXB": "UAE",
        "UNITED ARAB EMIRATES": "UAE",
        "US": "US",
        "USA": "US",
        "AMERICA": "US",
        "IN": "IN",
        "INDIA": "IN",
        "UNITED STATES": "US",
    }

    passport = passport_country.upper().strip()
    dest = destination.upper().strip()

    # Resolve aliases (alias keys are stored uppercase)
    passport = country_aliases.get(passport, passport)
    dest = country_aliases.get(dest, dest)

    data = _load_visa_data()

    match = next(
        (
            r
            for r in data["requirements"]
            if r["passport_country"].upper() == passport.upper()
            and r["destination"].upper() == dest.upper()
        ),
        None,
    )

    if not match:
        return {
            "passport_country": passport_country,
            "destination": destination,
            "status": "Data not available",
            "message": (
                f"Visa requirement data not found for {passport_country} → {destination}. "
                "Please check the official embassy website or IATA Travel Centre for accurate information."
            ),
            "official_resource": "https://www.iatatravelcentre.com/",
        }

    return {
        "passport_country": passport,
        "destination": dest,
        "visa_required": match["visa_required"],
        "entry_type": match["entry_type"],
        "max_stay_days": match["max_stay_days"],
        "processing_time": match["processing_time"],
        "important_notes": match["notes"],
        "disclaimer": "Requirements may change. Always verify with the official embassy before travel.",
    }
