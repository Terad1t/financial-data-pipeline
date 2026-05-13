import pandas as pd

merchants = [
    {"name": "Amazon", "category": "E-commerce", "country": "Brazil"},
    {"name": "Steam", "category": "Games", "country": "USA"},
    {"name": "Uber", "category": "Transport", "country": "Brazil"},
    {"name": "iFood", "category": "Food", "country": "Brazil"},
    {"name": "Mercado Livre", "category": "Marketplace", "country": "Brazil"},
]

df = pd.DataFrame(merchants)
df.to_csv("data/merchants.csv", index=False)

print("Merchants generated successfully!")