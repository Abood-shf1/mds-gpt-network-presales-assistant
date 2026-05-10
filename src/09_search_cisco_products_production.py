import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
PRODUCT_FILE = BASE_DIR / "data" / "product_knowledge" / "cisco_products_production.csv"


SEARCH_COLUMNS = [
    "vendor",
    "product_category",
    "product_family",
    "series",
    "model",
    "role",
    "deployment_layer",
    "port_count",
    "port_type",
    "poe_support",
    "uplink_options",
    "stacking_support",
    "routing_support",
    "sdwan_support",
    "wireless_support",
    "management",
    "license_tier",
    "software",
    "recommended_use_case",
    "presales_notes",
]


def load_products():
    if not PRODUCT_FILE.exists():
        raise FileNotFoundError(f"Product file not found: {PRODUCT_FILE}")

    data = pd.read_csv(PRODUCT_FILE)

    if data.empty:
        print("Product CSV is empty. Add product rows first.")
        return data

    return data.fillna("")


def score_row(row, query_words):
    combined_text = " ".join(str(row.get(col, "")) for col in SEARCH_COLUMNS).lower()

    score = 0
    for word in query_words:
        if word in combined_text:
            score += 1

    return score


def search_products(query, top_k=5):
    data = load_products()

    if data.empty:
        return []

    query_words = query.lower().split()

    scored = []

    for _, row in data.iterrows():
        score = score_row(row, query_words)

        if score > 0:
            scored.append((score, row))

    scored.sort(key=lambda item: item[0], reverse=True)

    return scored[:top_k]


def print_product(row):
    print("=" * 90)
    print(f"Model: {row['model']}")
    print(f"Series: {row['series']}")
    print(f"Category: {row['product_category']}")
    print(f"Role: {row['role']}")
    print(f"Layer: {row['deployment_layer']}")
    print(f"Ports: {row['port_count']} {row['port_type']}")
    print(f"PoE: {row['poe_support']} | Budget: {row['poe_budget_watts']}")
    print(f"Uplinks: {row['uplink_options']}")
    print(f"Stacking: {row['stacking_support']} | {row['stacking_bandwidth']}")
    print(f"Routing: {row['routing_support']}")
    print(f"SD-WAN: {row['sdwan_support']}")
    print(f"Use case: {row['recommended_use_case']}")
    print(f"Pre-Sales notes: {row['presales_notes']}")
    print(f"Validation required: {row['validation_required']}")
    print(f"EoS/EoL status: {row['eos_eol_status']}")
    print(f"Datasheet source: {row['datasheet_source']}")
    print(f"Last verified: {row['last_verified_date']} | Verified by: {row['verified_by']}")


def main():
    print("Cisco Production Product Search")
    print("Examples:")
    print("- 48 port poe access switch")
    print("- branch router sdwan")
    print("- core switch 10g uplink")
    print("Type 'exit' to quit.\n")

    while True:
        query = input("Search: ").strip()

        if query.lower() in ["exit", "quit"]:
            break

        results = search_products(query)

        if not results:
            print("No matching products found.\n")
            continue

        for score, row in results:
            print_product(row)

        print()


if __name__ == "__main__":
    main()