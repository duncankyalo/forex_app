import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import mean_squared_error
from sklearn.preprocessing import MinMaxScaler
from xgboost import XGBRegressor
from tensorflow.keras.models import load_model
from forex_app.models import ForexRate


def load_forex_data(base_currency="USD", target_currency="EUR", limit=200):
    """
    Load recent forex rates from MySQL.
    Returns a sorted pandas DataFrame.
    """
    records = ForexRate.objects.filter(
        base_currency=base_currency,
        target_currency=target_currency
    ).order_by('-updated_at')[:limit]

    if not records:
        print("No forex data found in the database.")
        return None

    df = pd.DataFrame.from_records(records.values('rate', 'updated_at'))
    df.rename(columns={'updated_at': 'Date', 'rate': 'Close'}, inplace=True)
    df.sort_values('Date', inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df


def evaluate_xgboost(model_path, df):
    """
    Evaluate a saved XGBoost model using RMSE.
    """
    X = np.arange(len(df)).reshape(-1, 1)
    y = df['Close'].values

    split = int(0.8 * len(X))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    model = XGBRegressor()
    model.load_model(model_path)

    preds = model.predict(X_test)
    rmse = mean_squared_error(y_test, preds) ** 0.5
    print("XGBoost RMSE:", rmse)

    return rmse, preds, y_test


def evaluate_lstm(model_path, df, lookback=5):
    """
    Evaluate a saved LSTM model using RMSE.
    """
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled = scaler.fit_transform(df[['Close']].values)

    X, y = [], []
    for i in range(lookback, len(scaled)):
        X.append(scaled[i - lookback:i, 0])
        y.append(scaled[i, 0])

    X, y = np.array(X), np.array(y)
    X = X.reshape(X.shape[0], X.shape[1], 1)

    split = int(0.8 * len(X))
    X_test = X[split:]
    y_test = y[split:]

    model = load_model(model_path)
    preds = model.predict(X_test)

    preds_rescaled = scaler.inverse_transform(preds)
    y_test_rescaled = scaler.inverse_transform(y_test.reshape(-1, 1))

    rmse = mean_squared_error(y_test_rescaled, preds_rescaled) ** 0.5
    print("LSTM RMSE:", rmse)

    return rmse, preds_rescaled, y_test_rescaled


def visualize_predictions(y_true, y_pred, title):
    """
    Plot actual vs predicted forex prices.
    """
    plt.figure(figsize=(10, 5))
    plt.plot(y_true, label='Actual', linewidth=2)
    plt.plot(y_pred, label='Predicted', linewidth=2, linestyle='dashed')
    plt.title(title)
    plt.xlabel('Time')
    plt.ylabel('Price')
    plt.legend()
    plt.grid(True)
    plt.show()


def compare_saved_models(xgb_path="xgb_model.json", lstm_path="lstm_model.h5", base="USD", target="EUR"):
    """
    Compare saved XGBoost and LSTM models.
    """
    df = load_forex_data(base, target)
    if df is None:
        return None

    rmse_xgb, preds_xgb, y_test_xgb = evaluate_xgboost(xgb_path, df)
    rmse_lstm, preds_lstm, y_test_lstm = evaluate_lstm(lstm_path, df)

    print()
    print(f"XGBoost RMSE: {rmse_xgb}")
    print(f"LSTM RMSE: {rmse_lstm}")

    if rmse_lstm < rmse_xgb:
        print("LSTM performed better.")
        visualize_predictions(y_test_lstm, preds_lstm, "LSTM Predictions")
    else:
        print("XGBoost performed better.")
        visualize_predictions(y_test_xgb, preds_xgb, "XGBoost Predictions")

    return {
        "xgboost_rmse": rmse_xgb,
        "lstm_rmse": rmse_lstm
    }
