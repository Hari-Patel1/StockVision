import yfinance as yf
import time
import sys
import requests
from colorama import Fore, Style
from functions.fetchNetworkDetails import get_ssid
from features.fetchStockDetails import fetch_stock_details



def validate_symbol(Input):

    try:
        requests.get("http://google.com", timeout=3)
    except requests.ConnectionError:
        print(Fore.RED + "No internet connection." + Style.RESET_ALL)
        time.sleep(0.35)
        print(Fore.RED + "Connect to a network and try again." + Style.RESET_ALL)
        return

    print("Finding " + "'" + Input + "'" + " on " + "'" + get_ssid() + "'")

    message = "searching"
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
    Stock = yf.Ticker(Input)
    FoundStatus = False
    info = Stock.info

    print()

    if "longName" in info and info is not None:
        FoundStatus = True

    if FoundStatus == False:
        print(Fore.RED + "Could not find details for " + Input + Style.RESET_ALL)
        time.sleep(0.5)
        print(Fore.RED + Input + " does not exist." + Style.RESET_ALL)

    if FoundStatus == True:
        print(Fore.GREEN + "Found " + info["longName"] + Style.RESET_ALL)
        fetch_stock_details(Input)


        