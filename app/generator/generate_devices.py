import pandas as pd
import random

device_types = ["Mobile", "Desktop"]
operating_systems = ["Android", "iOS", "Windows", "Linux", "MacOS"]

devices = []

for i in range(500):

    devices.append({
        "device_type": random.choice(device_types),
        "os": random.choice(operating_systems),
        "ip_address": f"192.168.0.{random.randint(1,255)}"
    })

df = pd.DataFrame(devices)

df.to_csv("data/devices.csv", index=False)

print("Devices generated successfully.")