import json
import logging
import os
import time

import pika

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("worker")

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/%2F")
QUEUE_NAME = os.getenv("QUEUE_NAME", "support.notifications")

_processed = set()


def handle_message(ch, method, properties, body: bytes) -> None:
    message_id = properties.message_id or ""
    if message_id and message_id in _processed:
        log.info("duplicate skipped: %s", message_id)
        ch.basic_ack(delivery_tag=method.delivery_tag)
        return

    payload = json.loads(body)
    ticket_id = payload["ticket_id"]

    log.info("notification sent for ticket_id=%s (event=%s)", ticket_id, payload.get("event"))

    if message_id:
        _processed.add(message_id)

    ch.basic_ack(delivery_tag=method.delivery_tag)


def main() -> None:
    while True:
        try:
            connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
            channel = connection.channel()
            channel.queue_declare(queue=QUEUE_NAME, durable=True)
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue=QUEUE_NAME, on_message_callback=handle_message)
            log.info("worker started, queue=%s", QUEUE_NAME)
            channel.start_consuming()
        except pika.exceptions.AMQPConnectionError:
            log.warning("rabbitmq unavailable, retry in 5s")
            time.sleep(5)


if __name__ == "__main__":
    main()