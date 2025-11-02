import yfinance as yf
import time
import sys
from colorama import Fore, Style
from datetime import datetime, timedelta
from functions.fetchNetworkDetails import get_ssid
from prediction.predictStockPrice import predict_stock_price

def fetch_stock_details(symbol):
    print()

    message = "Fetching details for " + "'" + symbol + "'" + " on " + "'" + get_ssid() + "'"
    duration = 2
    interval = 0.5
    dots = ["   ", ".  ", ".. ", "..."]
    i = 0
    end_time = time.time() + duration

    while time.time() < end_time:
        sys.stdout.write(Fore.CYAN + "\r" + message + dots[i % len(dots)] + Style.RESET_ALL)
        sys.stdout.flush()
        i += 1
        time.sleep(interval)

    print()

    start_date_daily = (datetime.today() - timedelta(days=5*365)).strftime("%Y-%m-%d")
    start_date_hourly = (datetime.today() - timedelta(days=365)).strftime("%Y-%m-%d")

    end_date = datetime.today().strftime("%Y-%m-%d")

    dailyData = yf.download(
        symbol, 
        start=start_date_daily, 
        end=end_date, 
        interval="1d",
        auto_adjust=True
    )

    hourlyData = yf.download(
        symbol, 
        start=start_date_hourly, 
        end=end_date, interval="1h",
        auto_adjust=True
    )

    daily_csv = symbol + "_daily.csv"
    hourly_csv = symbol + "_hourly.csv"

    dailyData.to_csv(daily_csv)
    hourlyData.to_csv(hourly_csv)

    print()
    print("Fetched historical details for " + "'" + symbol + "'")
    print(Fore.GREEN + "Daily data saved to 'PROGRAM_ROOT_DIRECTORY/daily_csv'" + Style.RESET_ALL)
    print(Fore.GREEN + "Hourly data saved to 'PROGRAM_ROOT_DIRECTORY/hourly_csv'" + Style.RESET_ALL)
    print()

    predict_stock_price(symbol)

