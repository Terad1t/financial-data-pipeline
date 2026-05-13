import pandas as pd
import random
from faker import Faker

fake = Faker()

users_df = pd.read_csv("data/users.csv")
merchants_df = pd.read_csv("data/merchants.csv")
devices_df = pd.read_csv("data/devices.csv")

transactions = []

transaction_types = [
    "PIX",
    "Credit Card",
    "Debit Card",
    "Bank Slip"
]

for i in range(10000):

    transactions.append({

        "user_id": random.randint(1, len(users_df)),

        "merchant_id": random.randint(1, len(merchants_df)),

        "device_id": random.randint(1, len(devices_df)),

        "amount": round(random.uniform(10, 5000), 2),

        "transaction_type": random.choice(transaction_types),

        "is_fraud": random.choice([True, False, False, False]),

        "created_at": fake.date_time_this_year()
    })

df = pd.DataFrame(transactions)

df.to_csv("data/transactions.csv", index=False)

print("Transactions generated successfully.")