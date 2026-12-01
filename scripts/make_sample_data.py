"""Generate messy sample input files (run once; output is committed to data/input)."""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(42)
OUT = Path(__file__).resolve().parents[1] / "data" / "input"
OUT.mkdir(parents=True, exist_ok=True)
REGIONS = ["North", "South", "East", "West"]
PRODUCTS = ["Basic", "Pro", "Enterprise"]


def rows(month: int, n: int):
    for i in range(n):
        d = date(2026, month, 1) + timedelta(days=random.randint(0, 27))
        yield {"order_id": f"{month:02d}-{i:03d}", "date": d,
               "region": random.choice(REGIONS), "product": random.choice(PRODUCTS),
               "amount": round(random.uniform(50, 900), 2)}


jan = pd.DataFrame(rows(1, 40))
jan.rename(columns={"order_id": "Order ID", "date": "Date", "region": "Region",
                    "product": "Product", "amount": "Amount"}).to_excel(OUT / "sales_2026_01.xlsx", index=False)

# February: semicolon CSV, dd.mm.yyyy dates, decimal commas, blanks, 2 duplicates of January rows
feb = pd.DataFrame(rows(2, 40))
feb["date"] = feb["date"].map(lambda d: d.strftime("%d.%m.%Y"))
feb["amount"] = feb["amount"].map(lambda a: f"{a:.2f}".replace(".", ","))
feb.loc[[3, 17], "region"] = ""
feb.loc[[8], "amount"] = ""
dup = jan.iloc[[0, 1]].copy()
dup["date"] = dup["date"].map(lambda d: d.strftime("%d.%m.%Y"))
dup["amount"] = dup["amount"].map(lambda a: f"{a:.2f}".replace(".", ","))
feb = pd.concat([feb, dup], ignore_index=True)
feb.rename(columns={"order_id": "Order ID", "date": "Date", "region": "Region",
                    "product": "Product", "amount": "Amount"}).to_csv(OUT / "sales_2026_02.csv", sep=";", index=False)

# March: comma CSV, dd/mm/yyyy, messy headers, an extra column, an in-file duplicate
mar = pd.DataFrame(rows(3, 40))
mar["date"] = mar["date"].map(lambda d: d.strftime("%d/%m/%Y"))
mar["sales_rep"] = [random.choice(["Anna", "Tom", "Li", ""]) for _ in range(len(mar))]
mar = pd.concat([mar, mar.iloc[[5]]], ignore_index=True)
mar.rename(columns={"order_id": " order id", "date": "DATE ", "region": "Region",
                    "product": "product", "amount": "Amount ", "sales_rep": "Sales Rep"}).to_csv(OUT / "sales_2026_03.csv", index=False)
print("sample files written to", OUT)
