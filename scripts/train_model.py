import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
from sklearn.preprocessing import MinMaxScaler
from xgboost import XGBRegressor
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from forex_app.models import ForexRate


def load_data(base, target, limit=500):
    """
    Load forex data from MySQL through Django ORM.
    Returns a pandas DataFrame.
    """
    records = ForexRate.objects.filter(
        base_currency=base,
        target_currency=target
    ).order_by('-updated_at')[:limit]

    if not records:
        print("No data found. Fetch forex data first.")
        return None

    data = pd.DataFrame.from_records(
        records.values('rate', 'updated_at')
    )
    data.rename(columns={'updated_at': 'Date', 'rate': 'Close'}, inplace=True)
    data.sort_values('Date', inplace=True)
    data.reset_index(drop=True, inplace=True)
    return data


def train_xgboost_model(data):
    """
    Train an XGBoost regression model on forex rates.
    """
    X = np.arange(len(data)).reshape(-1, 1)
    y = data['Close'].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

    model = XGBRegressor(n_estimators=100, learning_rate=0.05)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    rmse = mean_squared_error(y_test, preds) ** 0.5
    print("XGBoost RMSE:", rmse)

    return model, preds, y_test


def train_lstm_model(data, lookback=5):
    """
    Train an LSTM neural network on forex rates.
    """
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_data = scaler.fit_transform(data[['Close']].values)

    X, y = [], []
    for i in range(lookback, len(scaled_data)):
        X.append(scaled_data[i - lookback:i, 0])
        y.append(scaled_data[i, 0])

    X, y = np.array(X), np.array(y)
    X = X.reshape(X.shape[0], X.shape[1], 1)

    split = int(0.8 * len(X))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    model = Sequential([
        LSTM(64, return_sequences=True, input_shape=(lookback, 1)),
        LSTM(32),
        Dense(1)
    ])
    model.compile(optimizer='adam', loss='mse')
    model.fit(X_train, y_train, epochs=20, batch_size=16, verbose=0)

    preds = model.predict(X_test)
    preds_rescaled = scaler.inverse_transform(preds)
    y_test_rescaled = scaler.inverse_transform(y_test.reshape(-1, 1))

    rmse = mean_squared_error(y_test_rescaled, preds_rescaled) ** 0.5
    print("LSTM RMSE:", rmse)

    return model, preds_rescaled, y_test_rescaled


def compare_models(base, target):
    """
    Compare XGBoost and LSTM model accuracy on forex data.
    """
    data = load_data(base, target)
    if data is None:
        return None

    model_xgb, preds_xgb, y_test_xgb = train_xgboost_model(data)
    model_lstm, preds_lstm, y_test_lstm = train_lstm_model(data)

    rmse_xgb = mean_squared_error(y_test_xgb, preds_xgb) ** 0.5
    rmse_lstm = mean_squared_error(y_test_lstm, preds_lstm) ** 0.5

    print()
    if rmse_lstm < rmse_xgb:
        print("LSTM performed better.")
    else:
        print("XGBoost performed better.")

    return {
        "xgboost_rmse": rmse_xgb,
        "lstm_rmse": rmse_lstm
    }
