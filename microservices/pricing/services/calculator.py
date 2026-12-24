from contracts.catalog import dto as dto_catalog
from contracts.catalog.client import CatalogClient

from ..domain.exeptions import (
    InvalidPricingOperation,
    ProductNotFound,
    ProductUnavailable,
)
from ..domain.models import ProductItemData


async def get_menu_by_ids_product(
    catalog_client: CatalogClient,
    pizzeria_id: int,
    product_ids: list[int],
) -> dict[int, dto_catalog.MenuProduct]:

    response = await catalog_client.get_menu_products_by_product_ids(
        dto_catalog.GetMenuProductsByProductIdsRequest(
            pizzeria_id=pizzeria_id, product_ids=product_ids
        )
    )

    return {product.product_id: product for product in response.menu}


async def calculate_price(
    catalog_client: CatalogClient,
    pizzeria_id: int,
    products: list[ProductItemData],
) -> int:

    if not products:
        raise InvalidPricingOperation("Product list is empty")

    if any(product.count <= 0 for product in products):
        raise InvalidPricingOperation("Product count must be greater than zero")

    product_ids = list({product.product_id for product in products})

    menu_by_id = await get_menu_by_ids_product(
        catalog_client=catalog_client,
        pizzeria_id=pizzeria_id,
        product_ids=product_ids,
    )

    total = 0

    for item in products:
        product = menu_by_id.get(item.product_id)

        if product is None:
            raise ProductNotFound(f"Product {item.product_id} not found")

        if not product.is_available:
            raise ProductUnavailable(f"Product {item.product_id} is unavailable")

        total += product.price * item.count

    return total
