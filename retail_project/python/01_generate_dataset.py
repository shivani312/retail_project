"""
01_generate_dataset.py
-----------------------
Generates a realistic, Kaggle-"Sample Superstore"-style retail transactions
dataset. Schema, categories, and business patterns (e.g. deep discounts
eroding profit, Nov/Dec seasonality, Technology > Furniture > Office Supplies
margin ordering) mirror the real public dataset so every downstream artifact
(SQL, EDA, ML, Power BI) reflects realistic retail dynamics.

Output: ../data/superstore_sales.csv  (~9,800 rows, 21 columns)
"""

import numpy as np
import pandas as pd
from datetime import timedelta

rng = np.random.default_rng(42)
N = 9800

# ---------------------------------------------------------------------------
# 1. Reference / dimension data
# ---------------------------------------------------------------------------
regions_states_cities = {
    "West": {
        "California": ["Los Angeles", "San Francisco", "San Diego", "Sacramento"],
        "Washington": ["Seattle", "Spokane"],
        "Oregon": ["Portland", "Eugene"],
        "Nevada": ["Las Vegas", "Reno"],
    },
    "East": {
        "New York": ["New York City", "Buffalo", "Albany"],
        "Pennsylvania": ["Philadelphia", "Pittsburgh"],
        "Massachusetts": ["Boston", "Worcester"],
        "New Jersey": ["Newark", "Jersey City"],
    },
    "Central": {
        "Texas": ["Houston", "Dallas", "Austin", "San Antonio"],
        "Illinois": ["Chicago", "Springfield"],
        "Michigan": ["Detroit", "Ann Arbor"],
        "Ohio": ["Columbus", "Cleveland"],
    },
    "South": {
        "Florida": ["Miami", "Orlando", "Tampa"],
        "Georgia": ["Atlanta", "Savannah"],
        "North Carolina": ["Charlotte", "Raleigh"],
        "Tennessee": ["Nashville", "Memphis"],
    },
}

category_tree = {
    "Furniture": ["Bookcases", "Chairs", "Tables", "Furnishings"],
    "Office Supplies": ["Storage", "Binders", "Paper", "Art", "Labels", "Envelopes", "Supplies", "Fasteners"],
    "Technology": ["Phones", "Machines", "Accessories", "Copiers"],
}

# Base unit price ranges and typical margin behaviour per category
category_profile = {
    "Furniture":       {"price": (60, 900),  "base_margin": 0.08},
    "Office Supplies": {"price": (5, 250),   "base_margin": 0.22},
    "Technology":      {"price": (30, 2500), "base_margin": 0.18},
}

segments = ["Consumer", "Corporate", "Home Office"]
segment_weights = [0.51, 0.30, 0.19]

ship_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]
ship_mode_weights = [0.60, 0.19, 0.15, 0.06]

# Flatten region/state/city for sampling
flat_geo = []
for region, states in regions_states_cities.items():
    for state, cities in states.items():
        for city in cities:
            flat_geo.append((region, state, city))
flat_geo = np.array(flat_geo, dtype=object)

flat_products = []
for cat, subs in category_tree.items():
    for sub in subs:
        for i in range(1, 6):  # 5 product variants per sub-category
            flat_products.append((cat, sub, f"{sub} Model {i}"))
flat_products = np.array(flat_products, dtype=object)

# ---------------------------------------------------------------------------
# 2. Customers (fixed pool, so repeat purchases / CLV analysis is meaningful)
# ---------------------------------------------------------------------------
n_customers = 800
first_names = ["James","Mary","Robert","Patricia","John","Jennifer","Michael","Linda","David","Elizabeth",
               "William","Barbara","Richard","Susan","Joseph","Jessica","Thomas","Sarah","Charles","Karen",
               "Daniel","Nancy","Matthew","Lisa","Anthony","Betty","Mark","Margaret","Paul","Sandra"]
last_names = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez","Martinez",
              "Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin"]

customer_ids = [f"CU-{10000+i}" for i in range(n_customers)]
customer_names = [f"{rng.choice(first_names)} {rng.choice(last_names)}" for _ in range(n_customers)]
customer_segment = rng.choice(segments, size=n_customers, p=segment_weights)
# Some customers are disproportionately frequent buyers (realistic Pareto pattern)
customer_weight = rng.pareto(a=2.0, size=n_customers) + 0.1
customer_weight = customer_weight / customer_weight.sum()

# ---------------------------------------------------------------------------
# 3. Generate orders (an order can have 1-4 line items, like the real data)
# ---------------------------------------------------------------------------
rows = []
order_counter = 1
start_date = pd.Timestamp("2021-01-01")
end_date = pd.Timestamp("2024-12-31")
date_range_days = (end_date - start_date).days

row_id = 1
while len(rows) < N:
    cust_idx = rng.choice(n_customers, p=customer_weight)
    cust_id = customer_ids[cust_idx]
    cust_name = customer_names[cust_idx]
    seg = customer_segment[cust_idx]

    geo_idx = rng.integers(0, len(flat_geo))
    region, state, city = flat_geo[geo_idx]

    # Seasonality: bias order day-of-year toward Nov/Dec (holiday retail spike)
    day_offset = int(rng.triangular(0, date_range_days * 0.92, date_range_days))
    order_date = start_date + timedelta(days=day_offset)
    ship_mode = rng.choice(ship_modes, p=ship_mode_weights)
    ship_days = {"Same Day": 0, "First Class": rng.integers(1, 3), "Second Class": rng.integers(3, 5),
                 "Standard Class": rng.integers(4, 8)}[ship_mode]
    ship_date = order_date + timedelta(days=int(ship_days))

    order_id = f"US-{order_date.year}-{100000 + order_counter}"
    order_counter += 1

    n_items = rng.choice([1, 2, 3, 4], p=[0.55, 0.25, 0.13, 0.07])
    for _ in range(n_items):
        if len(rows) >= N:
            break
        prod_idx = rng.integers(0, len(flat_products))
        category, sub_category, product_name = flat_products[prod_idx]
        profile = category_profile[category]

        quantity = int(rng.integers(1, 14))
        unit_price = round(rng.uniform(*profile["price"]), 2)

        # Discount pattern: mostly 0-20%, occasional deep discounts (drives loss-making orders)
        discount = rng.choice(
            [0.0, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
            p=[0.35, 0.15, 0.12, 0.12, 0.08, 0.06, 0.05, 0.03, 0.02, 0.02]
        )

        sales = round(unit_price * quantity * (1 - discount), 2)
        margin = profile["base_margin"] - discount * 0.9  # deep discounts push margin negative
        noise = rng.normal(0, 0.04)
        profit = round(sales * (margin + noise), 2)

        rows.append({
            "Row ID": row_id,
            "Order ID": order_id,
            "Order Date": order_date.date().isoformat(),
            "Ship Date": ship_date.date().isoformat(),
            "Ship Mode": ship_mode,
            "Customer ID": cust_id,
            "Customer Name": cust_name,
            "Segment": seg,
            "Country": "United States",
            "City": city,
            "State": state,
            "Region": region,
            "Product ID": f"{category[:3].upper()}-{sub_category[:2].upper()}-{prod_idx:04d}",
            "Category": category,
            "Sub-Category": sub_category,
            "Product Name": product_name,
            "Sales": sales,
            "Quantity": quantity,
            "Discount": discount,
            "Profit": profit,
        })
        row_id += 1

df = pd.DataFrame(rows)

# A little realistic messiness for the Excel/Python cleaning steps to address
dup_sample = df.sample(frac=0.006, random_state=1)
df = pd.concat([df, dup_sample], ignore_index=True)          # duplicate rows
missing_idx = rng.choice(df.index, size=25, replace=False)
df.loc[missing_idx, "Ship Mode"] = np.nan                     # missing values
missing_idx2 = rng.choice(df.index, size=15, replace=False)
df.loc[missing_idx2, "Customer Name"] = np.nan

df.to_csv("/home/claude/retail_project/data/superstore_sales.csv", index=False)
print("Rows:", len(df), "Columns:", len(df.columns))
print(df.head(3).to_string())
