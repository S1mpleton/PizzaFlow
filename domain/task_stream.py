from datetime import datetime
from typing import AsyncIterator, Annotated

from fastapi import Depends
from pydantic import BaseModel, Field

from domain.pizzeria_tasks import TaskStatus
from infrastructure.redis.events import Events
from infrastructure.redis.getter import RedisClientDep


class StreamTask(BaseModel):
    id: int
    title: str
    description: str
    status: TaskStatus
    version: int
    updated_at: datetime


class TaskStream:
    def __init__(self, event_manager: Events):
        self.event_manager = event_manager

    async def subscribe_task_update(self, task_id: int) -> AsyncIterator[StreamTask]:
        async for data in self.event_manager.subscribe(f"task:{task_id}"):
            if data.get("type") != "message":
                continue

            yield StreamTask.model_validate(data.get("data"))

    async def publish_task_update(self, stream_task: StreamTask) -> None:
        await self.event_manager.publish(
            f"task:{stream_task.id}",
            stream_task.model_dump(mode="json")
        )


def get_task_stream(client: RedisClientDep) -> TaskStream:
    return TaskStream(Events(client))

TaskStreamGetter = Annotated[TaskStream, Depends(get_task_stream)]