import requests
import json
import sys
from pathlib import Path
from datetime import datetime
import csv

URL = ("https://www.nseindia.com/api/historicalOR/fo/derivatives"
    "?&from=01-08-2025&to=01-08-2025&optionType=CE&strikePrice=3040.00"
    "&expiryDate=28-Aug-2025&instrumentType=OPTSTK&year=2025&symbol=TCS")

URL_start = "https://www.nseindia.com/api/historicalOR/fo/derivatives?&from=01-08-2025&to=01-08-2025&optionType=PE&strikePrice="
URL_end = "&instrumentType=OPTSTK&year=2025&symbol=TCS"
url_middle = "&expiryDate="

values = [2920, 2940, 2960, 2980, 3000, 3020, 3040, 3060, 3080, 3100, 3120, 3140, 3160, 3180, 3200]
# values = []

def fetch(url):
    s = requests.Session()
    headers = {
     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
             "AppleWebKit/537.36 (KHTML, like Gecko) "
             "Chrome/124.0.0.0 Safari/537.36",
     "Accept": "application/json, text/plain, */*",
     "Referer": "https://www.nseindia.com/",
     "Origin": "https://www.nseindia.com",
    }
    # Prime session to obtain cookies and required headers
    s.get("https://www.nseindia.com", headers=headers, timeout=10)
    resp = s.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    return resp

# Initialize file with header
out_file = Path("results_PE.csv")
with out_file.open("w", encoding="utf-8") as f:
    f.write(f"# NSE Fetch Results\n\nGenerated: {datetime.utcnow().isoformat()}Z\n\n\n")
    writer = csv.writer(f)
    writer.writerow(["FH_STRIKE_PRICE", "FH_EXPIRY_DT", "FH_OPTION_TYPE", "FH_CLOSING_PRICE", "FH_SETTLE_PRICE", "FH_TOT_TRADED_QTY"])

# "28-Oct-2025"
for expiry in ["28-Aug-2025", "30-Sep-2025", "28-Oct-2025"]:
    for value in values:
        try:
            url = URL_start + str(value) + url_middle + expiry + URL_end
            resp = fetch(url)
            ctype = resp.headers.get("Content-Type", "")
            if "application/json" in ctype or resp.text.lstrip().startswith(("{", "[")):
                try:
                    data = resp.json()
                    data = data["data"]
                    print("***************************************")
                    print(f"Data for strike price {value}, {expiry}:")
                    
                    # Append to file immediately
                    with out_file.open("a", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerow([
                            data[0]["FH_STRIKE_PRICE"],
                            data[0]["FH_EXPIRY_DT"],
                            data[0]["FH_OPTION_TYPE"],
                            data[0]["FH_CLOSING_PRICE"],
                            data[0]["FH_SETTLE_PRICE"],
                            data[0]["FH_TOT_TRADED_QTY"]
                        ])
                    
                except (ValueError, KeyError, IndexError) as e:
                    print(f"ERROR: Failed to parse JSON for strike price {value}, {expiry}: {e}")
                    print(f"Response text: {resp.text[:500]}")
            else:
                print(f"ERROR: Non-JSON response for strike price {value}, {expiry}")
                print(f"Content-Type: {ctype}")
                print(f"Response text: {resp.text[:500]}")
        except requests.RequestException as e:
            print(f"ERROR: Request failed for strike price {value}, {expiry}: {e}")
        except Exception as e:
            print(f"ERROR: Unexpected error for strike price {value}, {expiry}: {e}")

print(f"\nSaved results to {out_file.resolve()}")