import json
import logging
import os

import pika

log = logging.getLogger(__name__)

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/%2F")
QUEUE_NAME = os.getenv("QUEUE_NAME", "support.notifications")


def publish_ticket_created(ticket_id: int) -> None:
   
    connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
    try:
        channel = connection.channel()
        channel.queue_declare(queue=QUEUE_NAME, durable=True)
        channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=json.dumps({"event": "ticket.created", "ticket_id": ticket_id}),
            properties=pika.BasicProperties(
                delivery_mode=2,
                message_id=f"notify:{ticket_id}",
                content_type="application/json",
            ),
        )
        log.info("published ticket.created ticket_id=%s", ticket_id)
    finally:
        connection.close()