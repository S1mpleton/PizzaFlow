from .login import router as login_router
from .pizzeria_tasks import router as pizzeria_tasks_router
from .users import router as users_router
from .files import router as files_router
from .pizzerias import router as pizzerias_router
from .pizzeria_tasks_stream import router as pizzeria_tasks_stream_router

pizzerias_router.include_router(
    pizzeria_tasks_router,
    prefix="/{pizzeria_id}",
)

pizzerias_router.include_router(
    pizzeria_tasks_stream_router,
    prefix="/{pizzeria_id}",
)

__all__ = (
    "login_router",
    "users_router",
    "files_router",
    "pizzerias_router",
)