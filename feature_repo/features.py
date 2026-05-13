from datetime import timedelta
from feast import Entity, FeatureView, Field, FileSource
from feast.types import Float64, Int64, String
import pandas as pd

# Entity — the thing we're looking up features for
# In your case a blockchain wallet address
wallet = Entity(
    name="wallet_id",
    description="Blockchain wallet address"
)

# Offline source — points to your S3 parquet files
# This is where historical training data lives
wallet_source = FileSource(
    path="data/wallet_features.parquet",
    timestamp_field="event_timestamp"
)

# Feature view — defines what features exist for each wallet
# Feast reads this to know what to serve from Redis or S3
wallet_features = FeatureView(
    name="wallet_features",
    entities=[wallet],
    ttl=timedelta(days=1),  # features expire after 1 day
    schema=[
        Field(name="transaction_count", dtype=Int64),
        Field(name="total_volume", dtype=Float64),
        Field(name="avg_transaction_size", dtype=Float64),
        Field(name="unique_counterparties", dtype=Int64),
        Field(name="failed_transaction_rate", dtype=Float64),
        Field(name="dominant_token", dtype=String),
        Field(name="risk_score", dtype=Float64),
    ],
    online=True,  # enables Redis serving
    source=wallet_source,
    tags={"team": "blockchain", "project": "dtcc-risk-scoring"}
)