import pandas as pd
import os

# Define paths
RAW_PATH = 'data/raw/csic_database.csv'
FEATURES_PATH = 'data/processed/processed_features.csv'

# Load raw dataset
df = pd.read_csv(RAW_PATH)

# Check for 'classification' column
if 'classification' not in df.columns:
    raise ValueError("Missing 'classification' column in raw dataset!")

# Rename 'classification' to 'label'
df.rename(columns={'classification': 'label'}, inplace=True)

# Optional feature engineering
if 'method' in df.columns:
    df['method_encoded'] = df['method'].astype('category').cat.codes
if 'URL' in df.columns:
    df['url_length'] = df['URL'].apply(lambda x: len(str(x)))
if 'content' in df.columns:
    df['content_length'] = df['content'].apply(lambda x: len(str(x)))
# Drop rows with any missing values
"""df.dropna(inplace=True)
# Save cleaned data
# Save everything together
os.makedirs('data/processed', exist_ok=True)
df.to_csv(FEATURES_PATH, index=False)

print("✅ Preprocessing complete")
print(f"Features + labels saved to: {FEATURES_PATH}")"""
# Drop rows with any missing values
df.dropna(inplace=True)

# Encode all string columns (except label)
for col in df.select_dtypes(include='object').columns:
    if col != 'label':
        df[col] = df[col].astype('category').cat.codes

# Save cleaned data
os.makedirs('data/processed', exist_ok=True)
df.to_csv('data/processed/processed_features.csv', index=False)

print("✅ Preprocessing complete")
print(f"Features + labels saved to: {FEATURES_PATH}")


