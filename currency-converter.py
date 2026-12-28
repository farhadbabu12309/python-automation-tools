#!/usr/bin/env python3
"""Convert an amount from one currency to another, using open.er-api.com
(no API key needed).

Usage:
    python currency-converter.py 100 USD BDT

Requires: requests  (pip install -r requirements.txt)
"""

import sys

import requests

API_URL = "https://open.er-api.com/v6/latest/{currency}"
TIMEOUT = 10


def main():
    if len(sys.argv) != 4:
        print("Usage: python currency-converter.py <amount> <FROM> <TO>")
        print("Example: python currency-converter.py 100 USD BDT")
        sys.exit(1)

    try:
        amount = float(sys.argv[1])
    except ValueError:
        print(f"Sorry, '{sys.argv[1]}' is not a valid amount. Enter a number, e.g. 100.")
        sys.exit(1)

    from_currency = sys.argv[2].upper()
    to_currency = sys.argv[3].upper()

    try:
        response = requests.get(API_URL.format(currency=from_currency), timeout=TIMEOUT)
        response.raise_for_status()
    except requests.exceptions.RequestException:
        print("Sorry, could not reach the exchange rate service. Check your internet and try again.")
        sys.exit(1)

    data = response.json()
    rates = data.get("rates", {})

    if from_currency not in rates and data.get("base_code") != from_currency:
        print(f"Sorry, '{from_currency}' is not a valid currency code.")
        sys.exit(1)

    if to_currency not in rates:
        print(f"Sorry, '{to_currency}' is not a valid currency code.")
        sys.exit(1)

    rate = rates[to_currency]
    converted = amount * rate

    print(f"{amount:g} {from_currency} = {converted:.2f} {to_currency}")
    print(f"1 {from_currency} = {rate:.2f} {to_currency}")
    date = data.get("time_last_update_utc")
    if date:
        print(f"Rate date: {date}")


if __name__ == "__main__":
    main()
