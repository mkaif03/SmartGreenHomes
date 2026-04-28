import pandas as pd
import matplotlib.pyplot as plt

# Load the data we generated
df = pd.read_csv('data/raw_usage.csv')

# Convert to datetime and plot the first 48 hours of Electricity
df['timestamp'] = pd.to_datetime(df['timestamp'])
sample = df.head(48)

plt.figure(figsize=(10,4))
plt.plot(sample['timestamp'], sample['electricity_kwh'], label='Electricity (kWh)')
plt.title("Day 1 Check: Behavioral Peaks (48 Hours)")
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()
plt.show()