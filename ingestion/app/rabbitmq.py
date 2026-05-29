import pika
import json
import logging
from .config import settings

logger = logging.getLogger(__name__)

def get_rabbitmq_channel():
    parameters = pika.URLParameters(settings.rabbitmq_url)
    connection = pika.BlockingConnection(parameters)
    channel = connection.channel()
    
    # Declare the exchange
    channel.exchange_declare(exchange='github.events', exchange_type='topic', durable=True)
    
    # Declare queues
    channel.queue_declare(queue='pr.events', durable=True)
    channel.queue_declare(queue='issue.events', durable=True)
    channel.queue_declare(queue='release.events', durable=True)
    
    # Bind queues to exchange with routing keys
    channel.queue_bind(exchange='github.events', queue='pr.events', routing_key='pr.*')
    channel.queue_bind(exchange='github.events', queue='issue.events', routing_key='issue.*')
    channel.queue_bind(exchange='github.events', queue='release.events', routing_key='release.*')
    
    return connection, channel

def publish_event(event_type: str, action: str, message: dict):
    """
    Publish an event to RabbitMQ.
    """
    try:
        connection, channel = get_rabbitmq_channel()
        
        # Map GitHub event_type to our routing prefixes
        prefix = event_type
        if event_type == 'pull_request':
            prefix = 'pr'
        elif event_type == 'issues':
            prefix = 'issue'
        elif event_type == 'release':
            prefix = 'release'
            
        routing_key = f"{prefix}.{action}" if action else prefix
        
        channel.basic_publish(
            exchange='github.events',
            routing_key=routing_key,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2,  # make message persistent
            )
        )
        connection.close()
    except Exception as e:
        logger.error(f"Failed to publish to RabbitMQ: {str(e)}")
        raise
