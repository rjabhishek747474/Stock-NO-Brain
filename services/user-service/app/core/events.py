"""
Event handling for Redis Pub/Sub.
"""

import redis.asyncio as redis
from typing import Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Global Redis client
redis_client: Optional[redis.Redis] = None


async def setup_events():
    """Initialize Redis connection for events."""
    global redis_client
    
    try:
        redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
        await redis_client.ping()
        logger.info("Redis connection established")
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")
        redis_client = None


async def shutdown_events():
    """Close Redis connection."""
    global redis_client
    
    if redis_client:
        await redis_client.close()
        logger.info("Redis connection closed")


async def publish_event(channel: str, event_data: dict) -> bool:
    """
    Publish an event to a Redis channel.
    
    Args:
        channel: Channel name
        event_data: Event data as dictionary
        
    Returns:
        True if published successfully
    """
    global redis_client
    
    if redis_client is None:
        logger.warning("Redis not connected, skipping event publish")
        return False
    
    try:
        import json
        await redis_client.publish(channel, json.dumps(event_data))
        logger.debug(f"Published event to {channel}")
        return True
    except Exception as e:
        logger.error(f"Failed to publish event: {e}")
        return False


# Event channel constants
class EventChannels:
    USER_CREATED = "events:user:created"
    USER_UPDATED = "events:user:updated"
    USER_ONBOARDED = "events:user:onboarded"
    USER_DELETED = "events:user:deleted"


async def publish_user_created(user_id: str, email: str):
    """Publish user created event."""
    from datetime import datetime
    
    await publish_event(
        EventChannels.USER_CREATED,
        {
            "event_type": "user.created",
            "user_id": user_id,
            "email": email,
            "timestamp": datetime.utcnow().isoformat(),
            "source_service": "user-service",
        }
    )


async def publish_user_onboarded(user_id: str, persona: str):
    """Publish user onboarded event."""
    from datetime import datetime
    
    await publish_event(
        EventChannels.USER_ONBOARDED,
        {
            "event_type": "user.onboarded",
            "user_id": user_id,
            "persona": persona,
            "timestamp": datetime.utcnow().isoformat(),
            "source_service": "user-service",
        }
    )
