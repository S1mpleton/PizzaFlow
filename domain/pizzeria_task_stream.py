from datetime import datetime
from typing import AsyncIterator, Annotated

from fastapi import Depends
from pydantic import BaseModel

from domain.pizzeria_tasks import TaskStatus
from infrastructure.redis.events import Events
from infrastructure.redis.getter import RedisClientDep


class StreamTaskData(BaseModel):
    id: int
    pizzeria_id: int
    title: str
    description: str
    status: TaskStatus
    version: int
    updated_at: datetime


class TaskStream:
    def __init__(self, event_manager: Events):
        self.event_manager = event_manager

    async def subscribe_task_update(self, pizzeria_id: int, task_id: int) -> AsyncIterator[StreamTaskData]:
        async for data in self.event_manager.subscribe(f"pizzeria_task:{pizzeria_id}:{task_id}"):
            if data.get("type") != "message":
                continue

            yield StreamTaskData.model_validate(data.get("data"))

    async def publish_task_update(self, stream_task: StreamTaskData) -> None:
        await self.event_manager.publish(
            f"pizzeria_task:{stream_task.pizzeria_id}:{stream_task.id}",
            stream_task.model_dump(mode="json")
        )


def get_task_stream(client: RedisClientDep) -> TaskStream:
    return TaskStream(Events(client))

TaskStreamGetter = Annotated[TaskStream, Depends(get_task_stream)]