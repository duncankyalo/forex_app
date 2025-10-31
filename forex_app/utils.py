import requests
import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error
from math import sqrt
from datetime import datetime, timedelta
from .models import ForexRate


# Fetch historical forex data from Alpha Vantage API
def get_forex_data(base='EUR', target='USD', api_key='RULHTPRZMKMFZ507'):
    try:
        url = f'https://www.alphavantage.co/query?function=FX_DAILY&from_symbol={base}&to_symbol={target}&apikey={api_key}&outputsize=compact'
        response = requests.get(url)

        if response.status_code != 200:
            raise Exception(f"HTTP Error {response.status_code}")

        data = response.json()

        if "Time Series FX (Daily)" not in data:
            print("Error response:", data)
            raise Exception("Invalid API response or API limit reached.")

        fx_data = data["Time Series FX (Daily)"]
        df = pd.DataFrame([
            {"Date": date, "Close": float(fx_data[date]["4. close"])}
            for date in fx_data
        ])

        df["Date"] = pd.to_datetime(df["Date"])
        df.sort_values("Date", inplace=True)
        df.set_index("Date", inplace=True)

        return df

    except Exception as e:
        print("Error fetching forex data:", e)
        return pd.DataFrame()


# Compute Root Mean Square Error (model accuracy)
def calculate_rmse(y_true, y_pred):
    try:
        rmse = sqrt(mean_squared_error(y_true, y_pred))
        return rmse
    except Exception as e:
        print("Error calculating RMSE:", e)
        return None


# Save forex data to MySQL database
def save_to_database(df, base='EUR', target='USD'):
    try:
        for date, row in df.iterrows():
            ForexRate.objects.update_or_create(
                base_currency=base,
                target_currency=target,
                date=date,
                defaults={'rate': row['Close']}
            )
        print("Data saved successfully.")
    except Exception as e:
        print("Database save error:", e)


# Fetch last N days of forex data from the database
def get_recent_data(days=60, base='EUR', target='USD'):
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        queryset = ForexRate.objects.filter(
            base_currency=base,
            target_currency=target,
            date__range=[start_date, end_date]
        ).order_by('date')

        df = pd.DataFrame(list(queryset.values('date', 'rate')))
        df.rename(columns={'date': 'Date', 'rate': 'Close'}, inplace=True)
        df.set_index('Date', inplace=True)
        return df
    except Exception as e:
        print("Error retrieving data:", e)
        return pd.DataFrame()
