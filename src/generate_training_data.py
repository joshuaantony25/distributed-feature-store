import pandas as pd
import numpy as np
import boto3
import os
from datetime import datetime, timedelta
import random

# Your S3 bucket
BUCKET_NAME = "dtcc-pipeline-josh"


def generate_wallet_features(num_wallets=100, days_of_history=30):
    """
    Generate fake historical blockchain wallet features
    This simulates what your DTCC pipeline would produce
    """

    wallets = [f"0x{random.randint(100000, 999999):06x}" for _ in range(num_wallets)]
    tokens = ["AAPL-TOKEN", "TSLA-TOKEN", "MSFT-TOKEN", "GOOGL-TOKEN", "AMZN-TOKEN"]

    records = []

    for wallet in wallets:
        for day in range(days_of_history):
            timestamp = datetime.now() - timedelta(days=day)

            # Generate realistic looking features per wallet per day
            transaction_count = random.randint(1, 50)
            failed_count = random.randint(0, transaction_count // 5)

            record = {
                "wallet_id": wallet,
                "event_timestamp": timestamp,
                "created": timestamp,
                "transaction_count": transaction_count,
                "total_volume": round(random.uniform(1000, 1000000), 2),
                "avg_transaction_size": round(random.uniform(100, 50000), 2),
                "unique_counterparties": random.randint(1, 20),
                "failed_transaction_rate": round(failed_count / max(transaction_count, 1), 4),
                "dominant_token": random.choice(tokens),
                "risk_score": round(random.uniform(0, 1), 4)
            }
            records.append(record)

    df = pd.DataFrame(records)
    return df


def save_to_s3(df):
    """Save features as Parquet to S3"""

    # Save locally first
    local_path = "data/wallet_features.parquet"
    os.makedirs("data", exist_ok=True)
    df.to_parquet(local_path, index=False)
    print(f"Saved {len(df)} records to {local_path}")

    # Upload to S3
    s3 = boto3.client('s3', region_name='us-east-1')
    s3_key = "features/wallet_features.parquet"

    s3.upload_file(local_path, BUCKET_NAME, s3_key)
    print(f"Uploaded to s3://{BUCKET_NAME}/{s3_key}")

    return local_path


def main():
    print("Generating historical wallet features...")
    print("-" * 50)

    # Generate data
    df = generate_wallet_features(num_wallets=100, days_of_history=30)

    print(f"Generated {len(df)} records for {df['wallet_id'].nunique()} wallets")
    print(f"Date range: {df['event_timestamp'].min()} to {df['event_timestamp'].max()}")
    print(f"\nSample features:")
    print(df.head(3).to_string())

    # Save locally and upload to S3
    local_path = save_to_s3(df)

    print("\nDone! Training data ready in:")
    print(f"  Local: {local_path}")
    print(f"  S3: s3://{BUCKET_NAME}/features/wallet_features.parquet")


if __name__ == "__main__":
    main()