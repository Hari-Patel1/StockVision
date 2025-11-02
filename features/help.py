import os

def help_program():
    os.system('cls' if os.name == 'nt' else 'clear')
print("""
StockVision - AI Stock Prediction CLI
-------------------------------------
Predict short-term stock prices using a Transformer-based deep learning model 
trained on daily and hourly market data.

USAGE:
    python predictStockPrice.py [OPTIONS] <TICKER>

EXAMPLES:
    python predictStockPrice.py AAPL
    python predictStockPrice.py TSLA --epochs 50
    python predictStockPrice.py MSFT --show-news

OPTIONS:
    -h, --help         Show this help message and exit
    -e, --epochs N     Number of training epochs (default: 50)
    -d, --data PATH    Path to CSV data directory (default: ./)
    -n, --show-news    Fetch and display latest news sentiment (if integrated)
    -s, --save-model   Save the trained model for reuse
    -v, --verbose      Enable verbose training output
      
    (Unimplemented)

OUTPUT:
    Displays a color-coded prediction table with:
        - Timeframe: Daily & Hourly forecasts
        - Last Close: Most recent market close price
        - Predicted Price: Model’s next-step prediction
        - Confidence: Standard deviation of predictions
        - Confidence (1–10): Color-ranked confidence score
        - Action: BUY / SELL / HOLD recommendation

EXAMPLE OUTPUT:
    ┌──────────┬────────────┬────────────────┬──────────────┬────────────┬────────┐
    │ Timeframe│ Last Close │ Predicted Price│ Confidence   │ Rating(1-10)│ Action │
    ├──────────┼────────────┼────────────────┼──────────────┼────────────┼────────┤
    │ Daily    │ $193.25    │ $197.80        │ 0.0123       │ 9/10 (green)│ BUY    │
    │ Hourly   │ $195.40    │ $194.20        │ 0.0157       │ 7/10 (yellow)│ HOLD   │
    └──────────┴────────────┴────────────────┴──────────────┴────────────┴────────┘

NOTES:
    • The model uses historical price data and technical indicators.
    • For best results, ensure CSVs follow the format: 
        <TICKER>_daily.csv and <TICKER>_hourly.csv
    • Confidence values reflect model consistency, not guaranteed outcomes.

-------------------------------------
Created by Hari Patel
GitHub: https://github.com/Hari-Patel1/StockVision
""")