Устанавливаем библиотку для генерации Python кода
```shell
poetry add --group dev grpcio-tools
```

Компилируем протокол в Python, а так же анатации типов.
```shell
python -m grpc_tools.protoc --proto_path=. --python_out=. --grpc_python_out=. --pyi_out=. contracts/catalog/v1/catalog.proto
```


