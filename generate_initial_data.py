from src.simulator import generate_house_data
import os

# Create data folder if it doesn't exist
if not os.path.exists('data'):
    os.makedirs('data')

print("Generating 30 days of synthetic household data...")
df = generate_house_data(days=30)
df.to_csv('data/raw_usage.csv', index=False)
print("Done! File saved in data/raw_usage.csv")