from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from fastapi.sse import EventSourceResponse, ServerSentEvent
from collections.abc import AsyncIterable

from api.dependencies.permissions import RequirePizzeriaRole
from domain.pizzeria_member import EmployeeRole
from domain.pizzeria_task_stream import TaskStreamGetter


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks-stream 📝"],
)


@router.get("/stream", response_class=EventSourceResponse) # Pizzeria general monitor
async def task_stream_update(
        pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
        task_id: Annotated[int, Query(...)],
        task_stream: TaskStreamGetter,
) -> AsyncIterable[ServerSentEvent]:

    async for data in task_stream.subscribe_task_update(pizzeria_id, task_id):
        yield ServerSentEvent(
            event="task_updated",
            data=data,
            id=str(data.version),
            retry=3000
        )