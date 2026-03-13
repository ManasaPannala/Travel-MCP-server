import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "currencies.json")


def _load_currencies() -> dict:
    with open(DATA_PATH) as f:
        return json.load(f)


def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    """
    Convert an amount between currencies using latest exchange rates.

    Args:
        amount: Amount to convert (must be positive)
        from_currency: Source currency ISO code (e.g. 'USD', 'EUR', 'GBP')
        to_currency: Target currency ISO code (e.g. 'JPY', 'AED', 'INR')

    Returns:
        Converted amount with exchange rate details.
    """
    if amount <= 0:
        return {"error": "Amount must be a positive number."}

    data = _load_currencies()
    rates = data["rates"]
    symbols = data["symbols"]

    from_code = from_currency.upper().strip()
    to_code = to_currency.upper().strip()

    if from_code not in rates:
        available = ", ".join(rates.keys())
        return {
            "error": f"Unsupported currency '{from_code}'. Supported: {available}"
        }
    if to_code not in rates:
        available = ", ".join(rates.keys())
        return {
            "error": f"Unsupported currency '{to_code}'. Supported: {available}"
        }

    # Convert via USD base
    amount_in_usd = amount / rates[from_code]
    converted = amount_in_usd * rates[to_code]
    exchange_rate = rates[to_code] / rates[from_code]

    from_symbol = symbols.get(from_code, from_code)
    to_symbol = symbols.get(to_code, to_code)

    return {
        "input": {
            "amount": amount,
            "currency": from_code,
            "formatted": f"{from_symbol}{amount:,.2f}",
        },
        "output": {
            "amount": round(converted, 2),
            "currency": to_code,
            "formatted": f"{to_symbol}{converted:,.2f}",
        },
        "exchange_rate": round(exchange_rate, 6),
        "rate_description": f"1 {from_code} = {round(exchange_rate, 4)} {to_code}",
        "rates_as_of": data["last_updated"],
        "disclaimer": "Rates are indicative. Live rates differ slightly. Check your bank or Wise for actual transfer costs.",
    }
