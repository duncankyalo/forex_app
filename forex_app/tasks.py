from celery import shared_task
import requests
from datetime import datetime
from .models import ForexRate

API_KEY = 'RULHTPRZMKMFZ507'
BASE = 'EUR'
TARGET = 'USD'
URL = f'https://www.alphavantage.co/query?function=CURRENCY_EXCHANGE_RATE&from_currency={BASE}&to_currency={TARGET}&apikey={API_KEY}'

@shared_task
def fetch_live_forex_data():
    try:
        response = requests.get(URL)
        data = response.json()

        if "Realtime Currency Exchange Rate" not in data:
            print("API limit reached or invalid response")
            return

        rate_info = data["Realtime Currency Exchange Rate"]
        rate = float(rate_info["5. Exchange Rate"])
        timestamp = datetime.strptime(rate_info["6. Last Refreshed"], "%Y-%m-%d %H:%M:%S")

        # Save to DB
        ForexRate.objects.create(
            base_currency=BASE,
            target_currency=TARGET,
            rate=rate,
            date=timestamp
        )
        print(f"Saved rate: {rate} at {timestamp}")

    except Exception as e:
        print("Error fetching forex data:", e)
