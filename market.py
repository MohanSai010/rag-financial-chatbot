import yfinance as yf
import numpy as np
from sklearn.linear_model import LinearRegression
import logging

# 🔥 Hide yfinance warnings
logging.getLogger("yfinance").setLevel(logging.CRITICAL)


# ---------------- FETCH DATA ----------------
def fetch_data(company_name):

    name = company_name.upper()

    # Smart ticker handling
    if name in ["TCS", "INFOSYS", "RELIANCE"]:
        tickers = [
            name + ".NS",   # NSE
            name + ".BO"    # BSE
        ]
    else:
        tickers = [
            name,           # US/global
            name + ".NS",
            name + ".BO"
        ]

    for t in tickers:
        data = yf.download(t, period="6mo", progress=False)

        if not data.empty:
            return data

    return None


# ---------------- PREDICT STOCK ----------------
def predict_stock(company_name):

    data = fetch_data(company_name)

    if data is None:
        return None, None

    # Take last 30 days
    data = data.reset_index().tail(30)

    X = np.arange(len(data)).reshape(-1, 1)
    y = data["Close"].values

    # Train simple model
    model = LinearRegression()
    model.fit(X, y)

    predicted = float(model.predict([[len(data)]])[0])
    last_price = float(y[-1])

    trend = "UP 📈" if predicted > last_price else "DOWN 📉"

    result = f"""
Current Price: {round(last_price, 2)}
Predicted Next Price: {round(predicted, 2)}
Trend: {trend}
"""

    return result, data