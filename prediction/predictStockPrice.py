import pandas as pd
import numpy as np
import time
from sklearn.preprocessing import MinMaxScaler
from colorama import Fore, Style
import tensorflow as tf
from tensorflow.keras import layers, models

SEQ_LEN = 60  # sequence length for model input

# ==================== FEATURE ENGINEERING ====================
def add_features(df):
    """Adds robust technical indicators safely."""
    df = df.copy()
    numeric_cols = ["Open", "High", "Low", "Close", "Volume"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        else:
            df[col] = 0.0
    df = df.dropna(subset=["Close"])

    # Indicators
    df["MA_20"] = df["Close"].rolling(window=20, min_periods=1).mean()
    df["MA_50"] = df["Close"].rolling(window=50, min_periods=1).mean()
    df["Return"] = df["Close"].pct_change().fillna(0.0)
    df["Volatility"] = df["Return"].rolling(window=20, min_periods=1).std().fillna(0.0)
    return df

# ==================== SEQUENCE PREPARATION ====================
def prepare_sequences(df, features):
    df = add_features(df)
    scaler = MinMaxScaler()
    scaled_data = scaler.fit_transform(df[features])

    X, y = [], []
    for i in range(SEQ_LEN, len(scaled_data)):
        X.append(scaled_data[i-SEQ_LEN:i])
        y.append(scaled_data[i, 0])
    return np.array(X), np.array(y), scaler

# ==================== MODEL BUILDING ====================
def build_transformer(input_shape):
    """Transformer model with Dropout."""
    inputs = layers.Input(shape=input_shape)
    x = layers.LayerNormalization()(inputs)
    x = layers.MultiHeadAttention(num_heads=4, key_dim=input_shape[1])(x, x)
    x = layers.Dropout(0.1)(x)
    x = layers.GlobalAveragePooling1D()(x)
    x = layers.Dense(64, activation="relu")(x)
    x = layers.Dropout(0.1)(x)
    x = layers.Dense(32, activation="relu")(x)
    outputs = layers.Dense(1)(x)
    model = models.Model(inputs=inputs, outputs=outputs)
    model.compile(optimizer="adam", loss="mse")
    return model

# ==================== PREDICTION LOGIC ====================
def predict_next(csv_path, seq_len=SEQ_LEN):
    """Train Transformer and predict next close + confidence."""
    try:
        df = pd.read_csv(csv_path, index_col=0, parse_dates=True)
    except Exception as e:
        print(Fore.RED + f"Error reading {csv_path}: {e}" + Style.RESET_ALL)
        return np.nan, np.nan, "N/A", np.nan

    if len(df) < seq_len + 10:
        print(Fore.RED + f"Not enough data in {csv_path}" + Style.RESET_ALL)
        return np.nan, np.nan, "N/A", np.nan

    df = add_features(df)
    features = ["Close", "Volume", "MA_20", "MA_50", "Return", "Volatility"]
    df = df.dropna(subset=features)

    if len(df) < seq_len + 1:
        print(Fore.RED + f"Insufficient rows after feature generation in {csv_path}" + Style.RESET_ALL)
        return np.nan, np.nan, "N/A", np.nan

    X, y, scaler = prepare_sequences(df, features)
    split = int(0.8 * len(X))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    model = build_transformer((X_train.shape[1], X_train.shape[2]))
    early_stop = tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)
    model.fit(X_train, y_train, epochs=50, batch_size=32,
              validation_data=(X_test, y_test), verbose=0, callbacks=[early_stop])

    # Prediction for next time step
    last_sequence = scaler.transform(df[features].iloc[-seq_len:])
    next_scaled = model.predict(last_sequence[np.newaxis, :, :], verbose=0)
    next_price = scaler.inverse_transform(
        np.hstack([next_scaled, np.zeros((1, len(features)-1))])
    )[0, 0]

    # Confidence calculation
    preds = model.predict(X_test[-10:], verbose=0)
    preds_inv = scaler.inverse_transform(
        np.hstack([preds, np.zeros((10, len(features)-1))])
    )[:, 0]
    last_close = df["Close"].iloc[-1]
    confidence = max(0.0, 1.0 - np.tanh(np.std(preds_inv) / last_close))

    action = (
        "BUY" if next_price > last_close * 1.01 else
        "SELL" if next_price < last_close * 0.99 else
        "HOLD"
    )

    return next_price, confidence, action, last_close

# ==================== MAIN CLI DISPLAY ====================
def predict_stock_price(symbol):
    daily_csv = f"{symbol}_daily.csv"
    hourly_csv = f"{symbol}_hourly.csv"

    print(Fore.CYAN + "\nStarting Transformer Predictions..." + Style.RESET_ALL)

    daily_price, daily_conf, daily_action, last_daily_close = predict_next(daily_csv)
    hourly_price, hourly_conf, hourly_action, last_hourly_close = predict_next(hourly_csv)

    # Rank confidence (scale 1–10)
    daily_rank = min(max(int(round(daily_conf * 10)), 1), 10)
    hourly_rank = min(max(int(round(hourly_conf * 10)), 1), 10)

    print()
    print(Fore.CYAN + f"{'Timeframe':<10} | {'Last Close':<12} | {'Predicted Price':<15} | {'Confidence (0-1)':<12} | {'Confidence Rank (1-10)':<13} | {'Action':<10}")
    print(Fore.CYAN + "-"*95 + Style.RESET_ALL)
    print(Fore.YELLOW + f"{'Daily':<10} | ${last_daily_close:<11.2f} | ${daily_price:<14.2f} | {daily_conf*100:<10.2f}% | {daily_rank:^13} | {daily_action:<10}" + Style.RESET_ALL)
    print(Fore.GREEN + f"{'Hourly':<10} | ${last_hourly_close:<11.2f} | ${hourly_price:<14.2f} | {hourly_conf*100:<10.2f}% | {hourly_rank:^13} | {hourly_action:<10}" + Style.RESET_ALL)
    print()

    time.sleep(4)