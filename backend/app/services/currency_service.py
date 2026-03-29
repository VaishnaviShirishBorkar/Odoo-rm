import httpx
import time
from app.config import get_settings

settings = get_settings()

# Simple in-memory cache for exchange rates
_rate_cache = {}
_cache_ttl = 3600  # 1 hour


class CurrencyService:
    def __init__(self):
        self.api_url = settings.CURRENCY_API_URL
        self.countries_url = settings.COUNTRIES_API_URL

    def get_rates(self, base_currency: str) -> dict:
        """Fetch exchange rates with caching."""
        cache_key = base_currency.upper()
        now = time.time()

        if cache_key in _rate_cache:
            cached = _rate_cache[cache_key]
            if now - cached["timestamp"] < _cache_ttl:
                return cached["rates"]

        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.get(f"{self.api_url}/{cache_key}")
                if response.status_code == 200:
                    data = response.json()
                    rates = data.get("rates", {})
                    _rate_cache[cache_key] = {"rates": rates, "timestamp": now}
                    return rates
        except Exception:
            pass

        return {}

    def convert(self, amount: float, from_currency: str, to_currency: str) -> dict:
        """Convert amount between currencies."""
        from_curr = from_currency.upper()
        to_curr = to_currency.upper()

        if from_curr == to_curr:
            return {"converted_amount": amount, "rate": 1.0}

        rates = self.get_rates(from_curr)
        if to_curr in rates:
            rate = rates[to_curr]
            return {
                "converted_amount": round(amount * rate, 2),
                "rate": rate
            }

        # Fallback: try reverse
        rates = self.get_rates(to_curr)
        if from_curr in rates:
            rate = 1 / rates[from_curr]
            return {
                "converted_amount": round(amount * rate, 2),
                "rate": round(rate, 6)
            }

        raise ValueError(f"Cannot convert {from_curr} to {to_curr}")

    def get_countries_currencies(self) -> list:
        """Fetch countries and currencies from REST Countries API."""
        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.get(self.countries_url)
                if response.status_code == 200:
                    data = response.json()
                    result = []
                    seen = set()
                    for country in data:
                        currencies = country.get("currencies", {})
                        name = country.get("name", {}).get("common", "")
                        for code, info in currencies.items():
                            if code not in seen:
                                seen.add(code)
                                result.append({
                                    "code": code,
                                    "name": info.get("name", ""),
                                    "symbol": info.get("symbol", ""),
                                    "country": name
                                })
                    return sorted(result, key=lambda x: x["code"])
        except Exception:
            pass

        return []
