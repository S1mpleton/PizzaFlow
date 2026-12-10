from collections.abc import AsyncIterator
from datetime import datetime
from typing import Annotated

from fastapi import Depends
from pydantic import BaseModel

from domain.events import EventData, EventStreamType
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

    async def publish_task_update(
        self,
        stream_task: StreamTaskData,
    ) -> None:

        event = EventData[StreamTaskData](
            event_type=EventStreamType.TASK_UPDATED, data=stream_task
        )

        await self.event_manager.publish(
            channel_key=f"pizzeria:{stream_task.pizzeria_id}:tasks",
            data=event.model_dump(mode="json"),
        )

    async def subscribe_task_update(
        self,
        pizzeria_id: int,
    ) -> AsyncIterator[EventData[StreamTaskData]]:

        async for message in self.event_manager.subscribe(
            f"pizzeria:{pizzeria_id}:tasks"
        ):
            if message["type"] != "message":
                continue

            yield EventData[StreamTaskData].model_validate_json(message["data"])


def get_task_stream(client: RedisClientDep) -> TaskStream:
    return TaskStream(Events(client))


TaskStreamGetter = Annotated[TaskStream, Depends(get_task_stream)]
