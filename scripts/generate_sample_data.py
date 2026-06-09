"""Generate sample finance CSV data for local testing."""
import csv, random, os
from datetime import date, timedelta

os.makedirs("data/sample", exist_ok=True)

desks = ["Equity", "FX", "Rates", "Credit", "Commodities"]
instruments = ["Swap", "Option", "Forward", "Future", "Bond"]
currencies = ["USD", "EUR", "CHF", "GBP", "JPY"]

rows = []
for i in range(5000):
    as_of = date(2024, 1, 1) + timedelta(days=random.randint(0, 90))
    mv = round(random.uniform(-1_000_000, 2_000_000), 2)
    rows.append({
        "trade_id":    f"TRD-{i:06d}",
        "desk":        random.choice(desks),
        "instrument":  random.choice(instruments),
        "currency":    random.choice(currencies),
        "notional":    round(random.uniform(100_000, 10_000_000), 2),
        "market_value": mv,
        "delta":       round(random.uniform(-1, 1), 4),
        "gamma":       round(random.uniform(-0.1, 0.1), 6),
        "vega":        round(random.uniform(-50_000, 50_000), 2),
        "as_of_date":  as_of.isoformat(),
    })

with open("data/sample/market_risk.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Generated {len(rows)} rows → data/sample/market_risk.csv")
