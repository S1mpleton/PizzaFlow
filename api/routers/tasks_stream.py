from typing import Annotated

from fastapi import APIRouter, Query
from fastapi.sse import EventSourceResponse, ServerSentEvent
from collections.abc import AsyncIterable

from domain.task_stream import TaskStreamGetter


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks-stream📝"],
)




@router.get("/stream", response_class=EventSourceResponse)
async def task_stream_update(
        task_id: Annotated[int, Query(...)],
        task_stream: TaskStreamGetter,
) -> AsyncIterable[ServerSentEvent]:

    async for data in task_stream.subscribe_task_update(task_id):
        yield ServerSentEvent(
            event="task_updated",
            data=data,
            id=str(data.version),
            retry = 3000
        )