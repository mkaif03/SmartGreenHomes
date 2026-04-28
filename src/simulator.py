import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_house_data(days=7):
    # Setup time parameters
    start_time = datetime.now() - timedelta(days=days)
    total_hours = days * 24
    
    timestamps = [start_time + timedelta(hours=i) for i in range(total_hours)]
    
    # 1. ELECTRICITY SIMULATION
    # Base load + Sine wave (peaks at 8 PM) + Random spikes
    base_elec = 0.3
    hour_series = np.array([t.hour for t in timestamps])
    # Sine wave adjusted to peak at hour 20 (8 PM)
    cyclic_elec = 0.8 * np.sin((hour_series - 14) * np.pi / 12) + 0.8
    noise_elec = np.random.normal(0.1, 0.05, total_hours)
    electricity = base_elec + cyclic_elec + noise_elec

    # 2. WATER SIMULATION
    # High spikes at hour 8 (Shower) and 19 (Dinner/Dishwasher)
    water = []
    for h in hour_series:
        usage = 2.0 + np.random.normal(0.5, 0.2) # Base flow
        if 7 <= h <= 9: # Morning Peak
            usage += np.random.uniform(30, 60)
        if 18 <= h <= 21: # Evening Peak
            usage += np.random.uniform(20, 40)
        water.append(max(0, usage))

    # 3. GAS SIMULATION
    # Zero usage mostly, spikes specifically for cooking hours
    gas = []
    for h in hour_series:
        if h in [7, 8, 12, 13, 19, 20]:
            usage = 0.4 + np.random.normal(0.1, 0.05)
        else:
            usage = 0.02 + np.random.normal(0.01, 0.005)
        gas.append(max(0, usage))

    # Combine into DataFrame
    df = pd.DataFrame({
        'timestamp': timestamps,
        'electricity_kwh': electricity,
        'water_liters': water,
        'gas_m3': gas
    })
    
    return df

# Run and Save
if __name__ == "__main__":
    sim_data = generate_house_data(days=30) # Generate a full month for training later
    sim_data.to_csv("home_consumption_data.csv", index=False)
    print(f"✅ Simulation Complete! Generated {len(sim_data)} rows of data.")
    print(sim_data.head())