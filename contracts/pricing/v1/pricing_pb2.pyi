from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class ProductItem(_message.Message):
    __slots__ = ("product_id", "count")
    PRODUCT_ID_FIELD_NUMBER: _ClassVar[int]
    COUNT_FIELD_NUMBER: _ClassVar[int]
    product_id: int
    count: int
    def __init__(self, product_id: _Optional[int] = ..., count: _Optional[int] = ...) -> None: ...

class CalculatePriceRequest(_message.Message):
    __slots__ = ("pizzeria_id", "product_items")
    PIZZERIA_ID_FIELD_NUMBER: _ClassVar[int]
    PRODUCT_ITEMS_FIELD_NUMBER: _ClassVar[int]
    pizzeria_id: int
    product_items: _containers.RepeatedCompositeFieldContainer[ProductItem]
    def __init__(self, pizzeria_id: _Optional[int] = ..., product_items: _Optional[_Iterable[_Union[ProductItem, _Mapping]]] = ...) -> None: ...

class CalculatePriceResponse(_message.Message):
    __slots__ = ("total_price",)
    TOTAL_PRICE_FIELD_NUMBER: _ClassVar[int]
    total_price: int
    def __init__(self, total_price: _Optional[int] = ...) -> None: ...
