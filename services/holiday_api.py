"""Public-holiday API client using Nager.Date (no API key required)."""
import requests


class HolidayAPI:
    BASE_URL = "https://date.nager.at/api/v3/PublicHolidays"

    def get_public_holidays(self, year, country_code="DE"):
        if not isinstance(year, int) or not 1900 <= year <= 2100:
            raise ValueError("Year must be between 1900 and 2100.")
        if not isinstance(country_code, str) or len(country_code) != 2 or not country_code.isalpha():
            raise ValueError("Country code must be a two-letter code, such as DE.")
        url = f"{self.BASE_URL}/{year}/{country_code.upper()}"
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, list):
                raise ValueError("Unexpected API response format.")
            return data
        except requests.RequestException as exc:
            raise RuntimeError(f"Holiday service is unavailable: {exc}") from exc
        except ValueError as exc:
            # Includes invalid JSON and unexpected response data.
            raise RuntimeError(f"Could not read holiday data: {exc}") from exc
