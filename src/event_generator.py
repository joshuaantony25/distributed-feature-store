import boto3
import json
import random
import time
from datetime import datetime

# Connect to SQS instead of Kinesis
sqs = boto3.client('sqs', region_name='us-east-1')

# Get your queue URL
QUEUE_URL = sqs.get_queue_url(QueueName='dtcc-blockchain-events')['QueueUrl']

WALLETS = [
    "0x1a2b3c4d5e6f",
    "0x7g8h9i0j1k2l",
    "0x3m4n5o6p7q8r",
    "0x9s0t1u2v3w4x",
    "0x5y6z7a8b9c0d"
]

TOKENS = ["AAPL-TOKEN", "TSLA-TOKEN", "MSFT-TOKEN", "GOOGL-TOKEN", "AMZN-TOKEN"]
EVENT_TYPES = ["TRANSFER", "ISSUANCE", "SETTLEMENT", "CORPORATE_ACTION", "FAILED_TRANSACTION"]


def generate_event():
    return {
        "event_id": f"evt_{random.randint(100000, 999999)}",
        "event_type": random.choice(EVENT_TYPES),
        "sender_wallet": random.choice(WALLETS),
        "receiver_wallet": random.choice(WALLETS),
        "token_id": random.choice(TOKENS),
        "amount": round(random.uniform(100, 10000), 2),
        "timestamp": datetime.now().isoformat(),
        "ledger_source": random.choice(["ETHEREUM_V2", "DTCC_V3"]),
        "status": random.choice(["SUCCESS", "FAILED", "PENDING"])
    }


def send_to_sqs(event):
    response = sqs.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps(event),
        MessageAttributes={
            'event_type': {
                'StringValue': event['event_type'],
                'DataType': 'String'
            },
            'ledger_source': {
                'StringValue': event['ledger_source'],
                'DataType': 'String'
            }
        }
    )
    return response


def main():
    print("Starting blockchain event generator...")
    print(f"Sending events to SQS queue: dtcc-blockchain-events")
    print("-" * 50)

    events_sent = 0

    while True:
        event = generate_event()
        response = send_to_sqs(event)
        events_sent += 1

        print(f"[{events_sent}] Sent {event['event_type']} | "
              f"Token: {event['token_id']} | "
              f"Amount: ${event['amount']} | "
              f"Source: {event['ledger_source']} | "
              f"MessageId: {response['MessageId'][:8]}...")

        time.sleep(1)


if __name__ == "__main__":
    main()