import subprocess
import os
from datetime import datetime, timedelta


def initialize_feast():
    """Initialize Feast feature store"""
    print("Initializing Feast feature store...")
    os.chdir("feature_repo")
    subprocess.run(["feast", "apply"], check=True)
    os.chdir("..")
    print("Feast initialized successfully")


def materialize_features():
    """
    Materialize features from S3 offline store into Redis online store
    """
    print("Materializing features from S3 to Redis...")

    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)

    os.chdir("feature_repo")
    subprocess.run([
        "feast",
        "materialize",
        start_date.strftime("%Y-%m-%dT%H:%M:%S"),
        end_date.strftime("%Y-%m-%dT%H:%M:%S")
    ], check=True)
    os.chdir("..")

    print("Materialization complete — Redis is now populated with latest features")


if __name__ == "__main__":
    initialize_feast()
    materialize_features()