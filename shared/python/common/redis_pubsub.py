"""
Redis Pub/Sub messaging for inter-service communication.
"""

import json
import asyncio
from datetime import datetime
from typing import Callable, Any, Optional
from dataclasses import dataclass, asdict, field
import redis.asyncio as redis


@dataclass
class Event:
    """
    Event message for pub/sub communication.
    
    Attributes:
        event_type: Type of event (e.g., "user.created", "order.placed")
        payload: Event data
        source_service: Service that published the event
        timestamp: ISO timestamp when event was created
        correlation_id: Optional ID for tracing related events
    """
    event_type: str
    payload: dict
    source_service: str
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    correlation_id: Optional[str] = None
    
    def to_json(self) -> str:
        """Serialize event to JSON string."""
        return json.dumps(asdict(self))
    
    @classmethod
    def from_json(cls, data: str) -> "Event":
        """Deserialize event from JSON string."""
        parsed = json.loads(data)
        return cls(**parsed)


# Channel definitions for different event types
CHANNELS = {
    # User events
    "user.created": "events:user:created",
    "user.updated": "events:user:updated",
    "user.onboarded": "events:user:onboarded",
    
    # Learning events
    "lesson.completed": "events:learning:lesson_completed",
    "quiz.passed": "events:learning:quiz_passed",
    "course.completed": "events:learning:course_completed",
    
    # Trading events
    "order.placed": "events:trading:order_placed",
    "order.executed": "events:trading:order_executed",
    "order.cancelled": "events:trading:order_cancelled",
    
    # Backtest events
    "backtest.started": "events:backtest:started",
    "backtest.completed": "events:backtest:completed",
    
    # Research events
    "score.calculated": "events:research:score_calculated",
    "mindmap.generated": "events:research:mindmap_generated",
}


class RedisPubSub:
    """
    Redis Pub/Sub client for inter-service messaging.
    
    Usage:
        # Publisher
        pubsub = RedisPubSub("redis://localhost:6379")
        await pubsub.connect()
        await pubsub.publish(
            CHANNELS["user.created"],
            Event(
                event_type="user.created",
                payload={"user_id": "123", "email": "user@example.com"},
                source_service="user-service",
            )
        )
        
        # Subscriber
        pubsub = RedisPubSub("redis://localhost:6379")
        await pubsub.connect()
        
        async def handle_user_created(event: Event):
            print(f"User created: {event.payload}")
        
        await pubsub.subscribe(CHANNELS["user.created"], handle_user_created)
        await pubsub.listen()
    """
    
    def __init__(self, redis_url: str):
        """
        Initialize Redis Pub/Sub client.
        
        Args:
            redis_url: Redis connection URL
        """
        self.redis_url = redis_url
        self.redis: Optional[redis.Redis] = None
        self.pubsub: Optional[redis.client.PubSub] = None
        self._handlers: dict[str, list[Callable]] = {}
        self._listening = False
    
    async def connect(self) -> None:
        """Connect to Redis."""
        self.redis = redis.from_url(self.redis_url, decode_responses=True)
        self.pubsub = self.redis.pubsub()
    
    async def disconnect(self) -> None:
        """Disconnect from Redis."""
        self._listening = False
        if self.pubsub:
            await self.pubsub.close()
        if self.redis:
            await self.redis.close()
    
    async def publish(self, channel: str, event: Event) -> int:
        """
        Publish an event to a channel.
        
        Args:
            channel: Channel name to publish to
            event: Event to publish
            
        Returns:
            Number of subscribers that received the message
        """
        if self.redis is None:
            raise RuntimeError("Redis not connected. Call connect() first.")
        
        return await self.redis.publish(channel, event.to_json())
    
    async def subscribe(self, channel: str, handler: Callable[[Event], Any]) -> None:
        """
        Subscribe to a channel with a handler function.
        
        Args:
            channel: Channel name to subscribe to
            handler: Async function to handle received events
        """
        if self.pubsub is None:
            raise RuntimeError("Redis not connected. Call connect() first.")
        
        if channel not in self._handlers:
            self._handlers[channel] = []
            await self.pubsub.subscribe(channel)
        
        self._handlers[channel].append(handler)
    
    async def unsubscribe(self, channel: str) -> None:
        """
        Unsubscribe from a channel.
        
        Args:
            channel: Channel name to unsubscribe from
        """
        if self.pubsub is None:
            return
        
        if channel in self._handlers:
            del self._handlers[channel]
            await self.pubsub.unsubscribe(channel)
    
    async def listen(self) -> None:
        """
        Start listening for messages.
        
        This is a blocking call that processes messages until stopped.
        """
        if self.pubsub is None:
            raise RuntimeError("Redis not connected. Call connect() first.")
        
        self._listening = True
        
        async for message in self.pubsub.listen():
            if not self._listening:
                break
            
            if message["type"] == "message":
                channel = message["channel"]
                try:
                    event = Event.from_json(message["data"])
                    handlers = self._handlers.get(channel, [])
                    
                    for handler in handlers:
                        try:
                            if asyncio.iscoroutinefunction(handler):
                                await handler(event)
                            else:
                                handler(event)
                        except Exception as e:
                            # Log error but continue processing
                            print(f"Error in handler for {channel}: {e}")
                            
                except json.JSONDecodeError as e:
                    print(f"Failed to parse message on {channel}: {e}")
    
    async def listen_background(self) -> asyncio.Task:
        """
        Start listening in a background task.
        
        Returns:
            Asyncio task that can be cancelled to stop listening
        """
        return asyncio.create_task(self.listen())
    
    def stop(self) -> None:
        """Stop listening for messages."""
        self._listening = False


class EventPublisher:
    """
    Convenience class for publishing events from a specific service.
    
    Usage:
        publisher = EventPublisher(redis_url, "user-service")
        await publisher.connect()
        await publisher.publish_user_created({"user_id": "123"})
    """
    
    def __init__(self, redis_url: str, service_name: str):
        self.pubsub = RedisPubSub(redis_url)
        self.service_name = service_name
    
    async def connect(self) -> None:
        await self.pubsub.connect()
    
    async def disconnect(self) -> None:
        await self.pubsub.disconnect()
    
    async def publish(
        self,
        event_type: str,
        payload: dict,
        correlation_id: Optional[str] = None,
    ) -> int:
        """Publish an event."""
        channel = CHANNELS.get(event_type)
        if channel is None:
            raise ValueError(f"Unknown event type: {event_type}")
        
        event = Event(
            event_type=event_type,
            payload=payload,
            source_service=self.service_name,
            correlation_id=correlation_id,
        )
        
        return await self.pubsub.publish(channel, event)
    
    # Convenience methods for common events
    async def publish_user_created(self, payload: dict) -> int:
        return await self.publish("user.created", payload)
    
    async def publish_lesson_completed(self, payload: dict) -> int:
        return await self.publish("lesson.completed", payload)
    
    async def publish_order_executed(self, payload: dict) -> int:
        return await self.publish("order.executed", payload)
