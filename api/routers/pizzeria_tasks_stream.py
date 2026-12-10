from collections.abc import AsyncIterable
from typing import Annotated

from fastapi import APIRouter, Path
from fastapi.sse import EventSourceResponse, ServerSentEvent
from sqlmodel import Session

from domain.events import EventStreamType
from domain.pizzeria_task_stream import StreamTaskData, TaskStreamGetter
from infrastructure.database.config import engine
from services import pizzeria_tasks as tasks_service

router = APIRouter(
    prefix="/tasks",
    tags=["Pizzeria 🍕 / Tasks 📝 / Stream 📡"],
)


@router.get(
    "/stream",
    response_class=EventSourceResponse,
)
async def task_stream_update(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    task_stream: TaskStreamGetter,
) -> AsyncIterable[ServerSentEvent]:

    with Session(engine) as session:
        pizzeria_tasks = tasks_service.get_tasks(
            session=session,
            pizzeria_id=pizzeria_id,
            limit=20,
            offset=0,
        )

        snapshot = [
            StreamTaskData.model_validate(task, from_attributes=True).model_dump(
                mode="json"
            )
            for task in pizzeria_tasks
        ]

    yield ServerSentEvent(
        event=EventStreamType.TASK_SNAPSHOT,
        data=snapshot,
        retry=3000,
    )

    # Listen for task updates and yield them as Server-Sent Events
    async for data in task_stream.subscribe_task_update(pizzeria_id):
        yield ServerSentEvent(
            event=EventStreamType.TASK_UPDATED,
            data=data.model_dump(mode="json"),
            retry=3000,
        )
