import pandas as pd
import os

# Load raw dataset
df = pd.read_csv('data/raw/csic_database.csv')

# Check for 'classification' column
if 'classification' not in df.columns:
    raise ValueError("No 'classification' column found in dataset!")

# Extract labels
labels = df['classification']

# Save to processed folder
os.makedirs('data/processed', exist_ok=True)
labels.to_csv('data/processed/labels.csv', index=False)

print("✅ Labels saved to data/processed/labels.csv")

