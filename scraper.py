import csv
import random

NUM_ROWS = 1000
OUTPUT_FILE = "cloud_performance_data.csv"

providers = ["AWS", "Azure", "GCP"]

regions = {
    "India": {
        "price": (0.03, 0.08),
        "latency": (40, 90),
        "availability": (98.5, 99.9)
    },
    "US": {
        "price": (0.05, 0.12),
        "latency": (20, 60),
        "availability": (99.0, 99.99)
    },
    "UK": {
        "price": (0.06, 0.14),
        "latency": (25, 70),
        "availability": (99.0, 99.95)
    },
    "Africa": {
        "price": (0.04, 0.10),
        "latency": (90, 180),
        "availability": (97.5, 99.0)
    },
    "Australia": {
        "price": (0.07, 0.16),
        "latency": (60, 120),
        "availability": (99.0, 99.95)
    }
}

# Provider-specific price multipliers (subtle, realistic differences)
provider_price_factor = {
    "AWS": 1.00,
    "Azure": 1.05,
    "GCP": 0.95
}

with open(OUTPUT_FILE, mode="w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["provider", "price", "latency", "region", "availability"])

    for _ in range(NUM_ROWS):
        provider = random.choice(providers)
        region = random.choice(list(regions.keys()))
        config = regions[region]

        base_price = random.uniform(*config["price"])
        price = round(base_price * provider_price_factor[provider], 4)

        latency = round(random.uniform(*config["latency"]), 2)
        availability = round(random.uniform(*config["availability"]), 3)

        writer.writerow([provider, price, latency, region, availability])

print(f"Multi-cloud dataset generated: {OUTPUT_FILE} ({NUM_ROWS} rows)")
