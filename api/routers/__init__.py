from .categories import router as categories_router
from .files import router as files_router
from .login import router as login_router
from .pizzeria_member import router as pizzeria_member_router
from .pizzeria_menu import router as pizzeria_menu_router
from .pizzeria_pricing import router as pizzeria_pricing_router
from .pizzeria_tasks import router as pizzeria_tasks_router
from .pizzeria_tasks_stream import router as pizzeria_tasks_stream_router
from .pizzerias import router as pizzerias_router
from .products import router as products_router
from .users import router as users_router

__all__ = (
    "categories_router",
    "files_router",
    "login_router",
    "pizzeria_member_router",
    "pizzeria_menu_router",
    "pizzeria_pricing_router",
    "pizzeria_tasks_router",
    "pizzeria_tasks_stream_router",
    "pizzerias_router",
    "products_router",
    "users_router",
)
