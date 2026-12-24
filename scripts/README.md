Запуск всех сервисов
```shell
poetry run python -m scripts.run_services
```

Запуск только gRPC сервисов
```shell
poetry run python -m scripts.run_services --grpc-only
```

Запуск скрипта для создания административной записи
```shell
python -m scripts.create_admin
```