import requests
from datetime import datetime
from forex_app.models import ForexRate

def fetch_forex_data(base_currency="USD", target_currencies=None):
    if target_currencies is None:
        target_currencies = ["EUR"]

    api_url = f"https://api.exchangerate.host/latest?base={base_currency}&symbols={','.join(target_currencies)}"

    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()

        rates = {}
        for target in target_currencies:
            rate = data.get("rates", {}).get(target)
            if rate is None:
                print(f"Warning: No rate found for {base_currency} -> {target}")
                rate = 0
            rates[target] = rate

            # Save to DB
            ForexRate.objects.create(
                base_currency=base_currency,
                target_currency=target,
                rate=rate,
                updated_at=datetime.now()
            )

        return rates

    except requests.exceptions.RequestException as e:
        print(f"Error fetching forex data: {e}")
        return {target: 0 for target in target_currencies}
