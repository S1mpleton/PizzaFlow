from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from api.dependencies.permissions import RequirePizzeriaRole
from api.schemas.pizzeria_tasks import (
    PizzeriaCreateTaskRequest,
    PizzeriaTaskPageResponse,
    PizzeriaTaskResponse,
    PizzeriaUpdateStatusTaskRequest,
    PizzeriaUpdateTaskRequest,
)
from domain.pizzeria_member import EmployeeRole
from domain.pizzeria_task_stream import StreamTaskData, TaskStreamGetter
from domain.pizzeria_tasks import (
    PizzeriaCreateTaskData,
    PizzeriaUpdateStatusTaskData,
    PizzeriaUpdateTaskData,
    TaskStatus,
)
from infrastructure.database.session import SessionDep
from services import pizzeria_tasks as tasks_service

router = APIRouter(
    prefix="/tasks",
    tags=["Pizzeria 🍕 / Tasks 📝"],
)


@router.post(
    "/create",
)
async def create_task(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    task_data: PizzeriaCreateTaskRequest,
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
    task_stream: TaskStreamGetter,
) -> PizzeriaTaskResponse:
    pizzeria_task = tasks_service.create_task(
        session, PizzeriaCreateTaskData(**task_data.model_dump()), pizzeria_id
    )

    await task_stream.publish_task_update(
        StreamTaskData.model_validate(pizzeria_task, from_attributes=True)
    )

    return PizzeriaTaskResponse.model_validate(pizzeria_task)


@router.get("/get/{task_id}", description="Get a specific pizzeria task")
async def get_task(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    task_id: Annotated[int, Path(..., description="The ID of the task")],
    user_id: Annotated[
        int,
        Depends(
            RequirePizzeriaRole(
                allowed_roles={
                    EmployeeRole.manager,
                    EmployeeRole.kitchen_staff,
                    EmployeeRole.courier,
                }
            )
        ),
    ],
    session: SessionDep,
) -> PizzeriaTaskResponse:
    pizzeria_task = tasks_service.get_task(
        session=session, task_id=task_id, pizzeria_id=pizzeria_id
    )

    return PizzeriaTaskResponse.model_validate(pizzeria_task)


@router.get("/page/limit-offset", description="limit-offset pagination")
async def get_tasks(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    user_id: Annotated[
        int,
        Depends(
            RequirePizzeriaRole(
                allowed_roles={
                    EmployeeRole.manager,
                    EmployeeRole.kitchen_staff,
                    EmployeeRole.courier,
                }
            )
        ),
    ],
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
    task_status: TaskStatus | None = None,
) -> list[PizzeriaTaskResponse]:
    pizzeria_tasks = tasks_service.get_tasks(
        session=session,
        pizzeria_id=pizzeria_id,
        limit=limit,
        offset=offset,
        sample_status=task_status,
    )

    return [PizzeriaTaskResponse.model_validate(task) for task in pizzeria_tasks]


@router.get(
    "/page/cursor",
    description="cursor pagination",
)
async def get_tasks_by_cursor(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    user_id: Annotated[
        int,
        Depends(
            RequirePizzeriaRole(
                allowed_roles={
                    EmployeeRole.manager,
                    EmployeeRole.kitchen_staff,
                    EmployeeRole.courier,
                }
            )
        ),
    ],
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor_task_data: str | None = None,
    task_status: TaskStatus | None = None,
) -> PizzeriaTaskPageResponse:
    tasks_list, cursor = tasks_service.get_tasks_by_cursor(
        session=session,
        pizzeria_id=pizzeria_id,
        limit=limit,
        cursor_task_data=cursor_task_data,
        task_status=task_status,
    )
    return PizzeriaTaskPageResponse(
        tasks=[
            PizzeriaTaskResponse.model_validate(task, from_attributes=True)
            for task in tasks_list
        ],
        next_cursor=cursor,
    )


@router.patch("/update/{task_id}", description="Update a pizzeria task")
async def update_task(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    task_id: Annotated[int, Path(..., description="The ID of the task")],
    update_task_data: PizzeriaUpdateTaskRequest,
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
    task_stream: TaskStreamGetter,
) -> PizzeriaTaskResponse:
    task = tasks_service.update_task(
        session=session,
        task_id=task_id,
        pizzeria_id=pizzeria_id,
        update_data=PizzeriaUpdateTaskData(**update_task_data.model_dump()),
    )

    response = PizzeriaTaskResponse.model_validate(task, from_attributes=True)

    await task_stream.publish_task_update(
        StreamTaskData.model_validate(task, from_attributes=True)
    )

    return response


@router.patch(
    "/update/{task_id}/status", description="Update status of a pizzeria task"
)
async def update_task_status(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    task_id: Annotated[int, Path(..., description="The ID of the task")],
    update_status_data: PizzeriaUpdateStatusTaskRequest,
    user_id: Annotated[
        int,
        Depends(
            RequirePizzeriaRole(
                allowed_roles={
                    EmployeeRole.manager,
                    EmployeeRole.kitchen_staff,
                    EmployeeRole.courier,
                }
            )
        ),
    ],
    session: SessionDep,
    task_stream: TaskStreamGetter,
) -> PizzeriaTaskResponse:

    task = tasks_service.update_actor_task_status(
        session=session,
        task_id=task_id,
        pizzeria_id=pizzeria_id,
        actor_id=user_id,
        update_data=PizzeriaUpdateStatusTaskData(**update_status_data.model_dump()),
    )

    response = PizzeriaTaskResponse.model_validate(task, from_attributes=True)

    await task_stream.publish_task_update(
        StreamTaskData.model_validate(task, from_attributes=True)
    )

    return response


@router.delete("/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    task_id: Annotated[int, Query(..., description="The ID of the task")],
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
) -> None:
    tasks_service.delete_task(session=session, pizzeria_id=pizzeria_id, task_id=task_id)
