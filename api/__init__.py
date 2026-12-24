from fastapi import APIRouter

from .routers import *

router_api = APIRouter(prefix="/api")

router_api.include_router(login_router)
router_api.include_router(users_router)
router_api.include_router(files_router)
router_api.include_router(categories_router)
router_api.include_router(products_router)

router_api.include_router(pizzerias_router)


router_api.include_router(
    pizzeria_tasks_router,
    prefix="/pizzerias/{pizzeria_id}",
)

router_api.include_router(
    pizzeria_tasks_stream_router,
    prefix="/pizzerias/{pizzeria_id}",
)

router_api.include_router(pizzeria_menu_router, prefix="/pizzerias/{pizzeria_id}")

router_api.include_router(pizzeria_pricing_router, prefix="/pizzerias/{pizzeria_id}")

router_api.include_router(pizzeria_member_router, prefix="/pizzerias/{pizzeria_id}")

__all__ = ("router_api",)
