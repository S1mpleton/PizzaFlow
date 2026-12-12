import base64

from pydantic import BaseModel


class InvalidCursorError(ValueError):
    pass


def encode_cursor(data: BaseModel) -> str:
    raw = data.model_dump_json().encode("utf-8")

    return base64.urlsafe_b64encode(raw).decode("ascii")


def decode_cursor[T: BaseModel](
    cursor: str,
    cursor_type: type[T],
) -> T:
    try:
        raw = base64.b64decode(
            cursor.encode("ascii"),
            altchars=b"-_",
            validate=True,
        )

        return cursor_type.model_validate_json(raw)

    except ValueError as exc:
        raise InvalidCursorError("Invalid cursor") from exc
