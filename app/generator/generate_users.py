from faker import Faker
import pandas as pd
import os

print(os.path.abspath("data/users.csv"))

fake = Faker("pt_BR")

users = []

for i in range(1000):

    users.append({
        "full_name": fake.name(),
        "email": fake.unique.email(),
        "country": "Brazil"
    })

df_users = pd.DataFrame(users)

df_users.to_csv(
    "data/users.csv",
    index=False,
    encoding="utf-8"
)

print(os.path.abspath("data/users.csv"))

print("Users generated successfully!")