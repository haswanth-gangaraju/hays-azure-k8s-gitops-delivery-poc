"""
Kafka consumer service.
Reads events from Kafka topic and processes them.
Demonstrates consumer group management and dead letter queue pattern.
"""
import os
import json
import logging
import time

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
KAFKA_TOPIC = os.environ.get("KAFKA_TOPIC", "api-events")
KAFKA_GROUP_ID = os.environ.get("KAFKA_GROUP_ID", "api-consumer-group")
DLQ_TOPIC = os.environ.get("DLQ_TOPIC", "api-events-dlq")
MAX_RETRIES = int(os.environ.get("MAX_RETRIES", "3"))


def process_event(event: dict) -> bool:
    """Process a single event. Returns True on success, False on failure."""
    try:
        logger.info(f"Processing event: source={event.get('source')}, ts={event.get('timestamp')}")
        # Simulate processing logic
        if not event.get("data"):
            raise ValueError("Empty event data")
        time.sleep(0.01)  # Simulate processing time
        return True
    except Exception as e:
        logger.error(f"Event processing failed: {e}")
        return False


def run_consumer():
    """Main consumer loop with retry and DLQ logic."""
    try:
        from confluent_kafka import Consumer, Producer, KafkaError

        consumer = Consumer({
            "bootstrap.servers": KAFKA_BOOTSTRAP,
            "group.id": KAFKA_GROUP_ID,
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        })
        dlq_producer = Producer({"bootstrap.servers": KAFKA_BOOTSTRAP})
        consumer.subscribe([KAFKA_TOPIC])

        logger.info(f"Consumer started. Topic={KAFKA_TOPIC}, Group={KAFKA_GROUP_ID}")

        while True:
            msg = consumer.poll(timeout=1.0)
            if msg is None:
                continue
            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                logger.error(f"Consumer error: {msg.error()}")
                continue

            try:
                event = json.loads(msg.value().decode("utf-8"))
                retry_count = int(msg.headers() or {}).get("retry_count", 0) if msg.headers() else 0

                if process_event(event):
                    consumer.commit(msg)
                    logger.info("Event committed successfully")
                elif retry_count < MAX_RETRIES:
                    # Re-publish with incremented retry count
                    dlq_producer.produce(
                        KAFKA_TOPIC,
                        value=msg.value(),
                        headers={"retry_count": str(retry_count + 1)}
                    )
                    dlq_producer.flush()
                    consumer.commit(msg)
                    logger.warning(f"Event re-queued for retry {retry_count + 1}/{MAX_RETRIES}")
                else:
                    # Max retries exceeded — send to DLQ
                    dlq_producer.produce(DLQ_TOPIC, value=msg.value())
                    dlq_producer.flush()
                    consumer.commit(msg)
                    logger.error(f"Event sent to DLQ after {MAX_RETRIES} retries")

            except json.JSONDecodeError as e:
                logger.error(f"Failed to deserialize event: {e}")
                consumer.commit(msg)

    except ImportError:
        logger.warning("confluent-kafka not available — running in simulation mode")
        logger.info("Consumer simulation: would process events from Kafka topic")


if __name__ == "__main__":
    run_consumer()
