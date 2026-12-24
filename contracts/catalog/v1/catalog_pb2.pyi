from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class MenuProduct(_message.Message):
    __slots__ = ("product_id", "category_id", "image_id", "name", "description", "price", "is_available")
    PRODUCT_ID_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_ID_FIELD_NUMBER: _ClassVar[int]
    IMAGE_ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    IS_AVAILABLE_FIELD_NUMBER: _ClassVar[int]
    product_id: int
    category_id: int
    image_id: int
    name: str
    description: str
    price: int
    is_available: bool
    def __init__(self, product_id: _Optional[int] = ..., category_id: _Optional[int] = ..., image_id: _Optional[int] = ..., name: _Optional[str] = ..., description: _Optional[str] = ..., price: _Optional[int] = ..., is_available: _Optional[bool] = ...) -> None: ...

class GetMenuProductRequest(_message.Message):
    __slots__ = ("pizzeria_id", "product_id")
    PIZZERIA_ID_FIELD_NUMBER: _ClassVar[int]
    PRODUCT_ID_FIELD_NUMBER: _ClassVar[int]
    pizzeria_id: int
    product_id: int
    def __init__(self, pizzeria_id: _Optional[int] = ..., product_id: _Optional[int] = ...) -> None: ...

class GetMenuProductsRequest(_message.Message):
    __slots__ = ("pizzeria_id",)
    PIZZERIA_ID_FIELD_NUMBER: _ClassVar[int]
    pizzeria_id: int
    def __init__(self, pizzeria_id: _Optional[int] = ...) -> None: ...

class GetMenuPageRequest(_message.Message):
    __slots__ = ("pizzeria_id", "limit", "cursor")
    PIZZERIA_ID_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    CURSOR_FIELD_NUMBER: _ClassVar[int]
    pizzeria_id: int
    limit: int
    cursor: str
    def __init__(self, pizzeria_id: _Optional[int] = ..., limit: _Optional[int] = ..., cursor: _Optional[str] = ...) -> None: ...

class GetMenuProductsByProductIdsRequest(_message.Message):
    __slots__ = ("pizzeria_id", "product_ids")
    PIZZERIA_ID_FIELD_NUMBER: _ClassVar[int]
    PRODUCT_IDS_FIELD_NUMBER: _ClassVar[int]
    pizzeria_id: int
    product_ids: _containers.RepeatedScalarFieldContainer[int]
    def __init__(self, pizzeria_id: _Optional[int] = ..., product_ids: _Optional[_Iterable[int]] = ...) -> None: ...

class AddMenuProductRequest(_message.Message):
    __slots__ = ("pizzeria_id", "product_id", "price", "is_available")
    PIZZERIA_ID_FIELD_NUMBER: _ClassVar[int]
    PRODUCT_ID_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    IS_AVAILABLE_FIELD_NUMBER: _ClassVar[int]
    pizzeria_id: int
    product_id: int
    price: int
    is_available: bool
    def __init__(self, pizzeria_id: _Optional[int] = ..., product_id: _Optional[int] = ..., price: _Optional[int] = ..., is_available: _Optional[bool] = ...) -> None: ...

class UpdateMenuProductRequest(_message.Message):
    __slots__ = ("pizzeria_id", "product_id", "price", "is_available")
    PIZZERIA_ID_FIELD_NUMBER: _ClassVar[int]
    PRODUCT_ID_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    IS_AVAILABLE_FIELD_NUMBER: _ClassVar[int]
    pizzeria_id: int
    product_id: int
    price: int
    is_available: bool
    def __init__(self, pizzeria_id: _Optional[int] = ..., product_id: _Optional[int] = ..., price: _Optional[int] = ..., is_available: _Optional[bool] = ...) -> None: ...

class DeleteMenuProductRequest(_message.Message):
    __slots__ = ("pizzeria_id", "product_id")
    PIZZERIA_ID_FIELD_NUMBER: _ClassVar[int]
    PRODUCT_ID_FIELD_NUMBER: _ClassVar[int]
    pizzeria_id: int
    product_id: int
    def __init__(self, pizzeria_id: _Optional[int] = ..., product_id: _Optional[int] = ...) -> None: ...

class GetMenuProductResponse(_message.Message):
    __slots__ = ("product",)
    PRODUCT_FIELD_NUMBER: _ClassVar[int]
    product: MenuProduct
    def __init__(self, product: _Optional[_Union[MenuProduct, _Mapping]] = ...) -> None: ...

class GetMenuProductsResponse(_message.Message):
    __slots__ = ("menu",)
    MENU_FIELD_NUMBER: _ClassVar[int]
    menu: _containers.RepeatedCompositeFieldContainer[MenuProduct]
    def __init__(self, menu: _Optional[_Iterable[_Union[MenuProduct, _Mapping]]] = ...) -> None: ...

class GetMenuProductsByProductIdsResponse(_message.Message):
    __slots__ = ("menu",)
    MENU_FIELD_NUMBER: _ClassVar[int]
    menu: _containers.RepeatedCompositeFieldContainer[MenuProduct]
    def __init__(self, menu: _Optional[_Iterable[_Union[MenuProduct, _Mapping]]] = ...) -> None: ...

class GetMenuPageResponse(_message.Message):
    __slots__ = ("menu", "next_cursor")
    MENU_FIELD_NUMBER: _ClassVar[int]
    NEXT_CURSOR_FIELD_NUMBER: _ClassVar[int]
    menu: _containers.RepeatedCompositeFieldContainer[MenuProduct]
    next_cursor: str
    def __init__(self, menu: _Optional[_Iterable[_Union[MenuProduct, _Mapping]]] = ..., next_cursor: _Optional[str] = ...) -> None: ...

class AddMenuProductResponse(_message.Message):
    __slots__ = ("product",)
    PRODUCT_FIELD_NUMBER: _ClassVar[int]
    product: MenuProduct
    def __init__(self, product: _Optional[_Union[MenuProduct, _Mapping]] = ...) -> None: ...

class UpdateMenuProductResponse(_message.Message):
    __slots__ = ("product",)
    PRODUCT_FIELD_NUMBER: _ClassVar[int]
    product: MenuProduct
    def __init__(self, product: _Optional[_Union[MenuProduct, _Mapping]] = ...) -> None: ...

class DeleteMenuProductResponse(_message.Message):
    __slots__ = ("is_success",)
    IS_SUCCESS_FIELD_NUMBER: _ClassVar[int]
    is_success: bool
    def __init__(self, is_success: _Optional[bool] = ...) -> None: ...
