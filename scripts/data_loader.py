import requests
from datetime import datetime, timedelta
from django.utils import timezone
from forex_app.models import ForexRate

# Example free API endpoint (replace with your own key or source)
API_URL = "https://api.exchangerate.host/latest"

def fetch_forex_data(base_currency="USD", target_currencies=None):
    """
    Fetch forex exchange rates from an external API.
    """
    if target_currencies is None:
        target_currencies = ["EUR", "GBP", "KES", "JPY", "UGX"]

    try:
        symbols = ",".join(target_currencies)
        response = requests.get(f"{API_URL}?base={base_currency}&symbols={symbols}")
        response.raise_for_status()
        data = response.json()

        rates = data.get("rates", {})
        save_forex_data(base_currency, rates)

        return rates

    except requests.RequestException as e:
        print("Error fetching forex data:", e)
        return None


def save_forex_data(base_currency, rates):
    """
    Save fetched forex data to the database.
    """
    for target_currency, rate in rates.items():
        ForexRate.objects.create(
            base_currency=base_currency,
            target_currency=target_currency,
            rate=rate,
            updated_at=timezone.now()
        )


def load_historical_data(base_currency="USD", target_currency="EUR", days=30):
    """
    Load historical forex data for analysis or visualization.
    """
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    url = f"https://api.exchangerate.host/timeseries?start_date={start_date}&end_date={end_date}&base={base_currency}&symbols={target_currency}"

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        historical_rates = []
        for date_str, rate_info in data["rates"].items():
            rate_value = rate_info.get(target_currency)
            historical_rates.append({
                "date": date_str,
                "rate": rate_value
            })
        return historical_rates

    except requests.RequestException as e:
        print("Error loading historical data:", e)
        return []


def update_forex_data():
    """
    Fetch and store the latest forex rates.
    Used in scheduled tasks (Celery or Cron).
    """
    print("Updating forex data...")
    fetch_forex_data("USD", ["EUR", "GBP", "KES", "JPY", "UGX"])
    print("Update complete.")
