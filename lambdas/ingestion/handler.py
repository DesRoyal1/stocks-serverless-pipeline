import os
import json
import time
import boto3
import urllib.request
import urllib.error
from datetime import datetime, timedelta
from decimal import Decimal

TABLE_NAME = os.environ["TABLE_NAME"]
API_KEY = os.environ["POLYGON_API_KEY"]

WATCHLIST = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA"]
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 1

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)


def get_previous_business_day():
    today = datetime.utcnow().date()
    day = today - timedelta(days=1)
    while day.weekday() >= 5:
        day -= timedelta(days=1)
    return str(day)


def get_stock_data(symbol, date_str):
    url = f"https://api.polygon.io/v1/open-close/{symbol}/{date_str}?adjusted=true&apiKey={API_KEY}"

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(json.dumps({
                "level": "INFO",
                "message": "Fetching stock data",
                "symbol": symbol,
                "date": date_str,
                "attempt": attempt
            }))

            with urllib.request.urlopen(url, timeout=10) as response:
                if response.status != 200:
                    raise Exception(f"HTTP {response.status}")

                data = json.loads(response.read().decode("utf-8"))

                print(json.dumps({
                    "level": "INFO",
                    "message": "Successfully fetched stock data",
                    "symbol": symbol,
                    "attempt": attempt
                }))

                return data

        except urllib.error.HTTPError as e:
            print(json.dumps({
                "level": "ERROR",
                "message": "HTTP error while fetching stock data",
                "symbol": symbol,
                "attempt": attempt,
                "statusCode": e.code
            }))

        except urllib.error.URLError as e:
            print(json.dumps({
                "level": "ERROR",
                "message": "URL error while fetching stock data",
                "symbol": symbol,
                "attempt": attempt,
                "reason": str(e.reason)
            }))

        except Exception as e:
            print(json.dumps({
                "level": "ERROR",
                "message": "Unexpected error while fetching stock data",
                "symbol": symbol,
                "attempt": attempt,
                "error": str(e)
            }))

        if attempt < MAX_RETRIES:
            time.sleep(RETRY_DELAY_SECONDS * attempt)

    return None


def calculate_percent_change(open_price, close_price):
    return ((close_price - open_price) / open_price) * 100


def lambda_handler(event, context):
    target_date = get_previous_business_day()
    biggest_mover = None
    failed_symbols = []

    print(json.dumps({
        "level": "INFO",
        "message": "Starting ingestion job",
        "targetDate": target_date,
        "watchlist": WATCHLIST
    }))

    for symbol in WATCHLIST:
        data = get_stock_data(symbol, target_date)

        if not data:
            failed_symbols.append(symbol)
            continue

        open_price = data.get("open")
        close_price = data.get("close")

        if open_price is None or close_price is None:
            print(json.dumps({
                "level": "WARNING",
                "message": "Missing open or close price",
                "symbol": symbol
            }))
            failed_symbols.append(symbol)
            continue

        percent_change = calculate_percent_change(open_price, close_price)

        candidate = {
            "date": target_date,
            "symbol": symbol,
            "percentChange": Decimal(str(round(percent_change, 2))),
            "closingPrice": Decimal(str(round(close_price, 2))),
        }

        print(json.dumps({
            "level": "INFO",
            "message": "Processed stock candidate",
            "symbol": symbol,
            "percentChange": float(candidate["percentChange"]),
            "closingPrice": float(candidate["closingPrice"])
        }))

        if biggest_mover is None or abs(candidate["percentChange"]) > abs(biggest_mover["percentChange"]):
            biggest_mover = candidate

    if biggest_mover is None:
        print(json.dumps({
            "level": "ERROR",
            "message": "No stock data processed successfully",
            "failedSymbols": failed_symbols
        }))
        return {
            "statusCode": 500,
            "body": json.dumps({
                "message": "No stock data processed successfully",
                "failedSymbols": failed_symbols
            })
        }

    table.put_item(Item=biggest_mover)

    print(json.dumps({
        "level": "INFO",
        "message": "Stored top mover successfully",
        "item": {
            "date": biggest_mover["date"],
            "symbol": biggest_mover["symbol"],
            "percentChange": float(biggest_mover["percentChange"]),
            "closingPrice": float(biggest_mover["closingPrice"])
        },
        "failedSymbols": failed_symbols
    }))

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Top mover stored successfully",
            "item": {
                "date": biggest_mover["date"],
                "symbol": biggest_mover["symbol"],
                "percentChange": float(biggest_mover["percentChange"]),
                "closingPrice": float(biggest_mover["closingPrice"])
            },
            "failedSymbols": failed_symbols
        })
    }