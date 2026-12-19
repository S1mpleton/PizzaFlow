from collections.abc import Iterable as _Iterable
from collections.abc import Mapping as _Mapping
from typing import ClassVar as _ClassVar

from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from google.protobuf.internal import containers as _containers

DESCRIPTOR: _descriptor.FileDescriptor

class ProductItem(_message.Message):
    __slots__ = ("count", "product_id")
    PRODUCT_ID_FIELD_NUMBER: _ClassVar[int]
    COUNT_FIELD_NUMBER: _ClassVar[int]
    product_id: int
    count: int
    def __init__(
        self, product_id: int | None = ..., count: int | None = ...
    ) -> None: ...

class CalculatePriceRequest(_message.Message):
    __slots__ = ("pizzeria_id", "products")
    PIZZERIA_ID_FIELD_NUMBER: _ClassVar[int]
    PRODUCTS_FIELD_NUMBER: _ClassVar[int]
    pizzeria_id: int
    products: _containers.RepeatedCompositeFieldContainer[ProductItem]
    def __init__(
        self,
        pizzeria_id: int | None = ...,
        products: _Iterable[ProductItem | _Mapping] | None = ...,
    ) -> None: ...

class CalculatePriceResponse(_message.Message):
    __slots__ = ("total_price",)
    TOTAL_PRICE_FIELD_NUMBER: _ClassVar[int]
    total_price: int
    def __init__(self, total_price: int | None = ...) -> None: ...
