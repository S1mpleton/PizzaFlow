from google.protobuf.json_format import MessageToDict
from google.protobuf.message import Message
from pydantic import BaseModel


def _from_proto[T: BaseModel](message: Message, model: type[T]) -> T:  # Gpt code
    data = MessageToDict(
        message,
        preserving_proto_field_name=True,
        always_print_fields_with_no_presence=True,
    )
    return model.model_validate(data)
