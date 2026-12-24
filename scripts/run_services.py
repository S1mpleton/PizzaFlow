import argparse
import asyncio
import multiprocessing as mp
import os
import signal
import socket
import sys
import time
from pathlib import Path

from redis import Redis
from redis.exceptions import RedisError

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
API_HOST, API_PORT = "127.0.0.1", 8000


async def serve(name, stopping):
    # Каждый процесс создаёт свои подключения и свой цикл событий.
    api = None
    if name == "FastAPI":
        import uvicorn

        api = uvicorn.Server(uvicorn.Config("main:app", host=API_HOST, port=API_PORT))
        task = asyncio.create_task(api.serve())
    else:
        if name == "Catalog":
            from infrastructure.database.config import create_db_and_tables
            from microservices.catalog.main import serve as start_grpc

            # В режиме --grpc-only приложение FastAPI не создаст таблицы.
            create_db_and_tables()
        else:
            from microservices.pricing.main import serve as start_grpc

        task = asyncio.create_task(start_grpc())

    while not task.done() and not stopping.is_set():
        await asyncio.sleep(0.2)

    if not task.done():
        if api is not None:
            api.should_exit = True
        else:
            task.cancel()  # Запускает finally в serve() микросервиса.
    try:
        await task
    except asyncio.CancelledError:
        if not stopping.is_set():
            raise


def worker(name, stopping):
    # Сигнал Ctrl+C обрабатывает родительский процесс.
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    asyncio.run(serve(name, stopping))


def check_processes(processes):
    for process in processes:
        if process.exitcode is not None:
            raise RuntimeError(f"{process.name} завершился с кодом {process.exitcode}.")


def start_service(ctx, processes, stopping, name, address):
    host, port = address.rsplit(":", 1)
    endpoint = (host.strip("[]"), int(port))
    # gRPC иногда позволяет нескольким серверам слушать один порт.
    try:
        family = socket.AF_INET6 if ":" in host else socket.AF_INET
        with socket.create_server(endpoint, family=family):
            pass
    except OSError as exc:
        raise RuntimeError(f"{name}: адрес {address} занят или недоступен.") from exc

    print(f"[{name}] запуск...", flush=True)
    process = ctx.Process(name=name, target=worker, args=(name, stopping))
    process.start()
    processes.append(process)

    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        check_processes(processes)
        try:
            with socket.create_connection(endpoint, timeout=0.3):
                print(f"[{name}] {address} — порт открыт", flush=True)
                return
        except OSError:
            time.sleep(0.15)
    raise RuntimeError(f"{name} не открыл {address} за 30 секунд.")


def main():
    parser = argparse.ArgumentParser(description="Локальный запуск PizzaFlow")
    parser.add_argument("--grpc-only", action="store_true", help="Без FastAPI")
    args = parser.parse_args()

    # От рабочей директории зависят и .env, и путь SQLite database.db.
    if not (ROOT / "microservices/catalog/main.py").is_file():
        print(
            "Помести файл в корень PizzaFlow или в папку scripts проекта.",
            file=sys.stderr,
        )
        return 1
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT))
    from contracts.catalog.config import settings as catalog
    from contracts.pricing.config import settings as pricing
    from infrastructure.redis.config import settings as redis

    ctx = mp.get_context("spawn")
    stopping = ctx.Event()
    processes = []
    try:
        with Redis.from_url(
            redis.redis_url, socket_connect_timeout=2, socket_timeout=2
        ) as client:
            client.ping()

        services = [
            ("Catalog", catalog.catalog_server_url),
            ("Pricing", pricing.pricing_server_url),
        ]
        if not args.grpc_only:
            services.append(("FastAPI", f"{API_HOST}:{API_PORT}"))
        for name, address in services:
            start_service(ctx, processes, stopping, name, address)

        if not args.grpc_only:
            print(f"Swagger: http://{API_HOST}:{API_PORT}/docs", flush=True)
        print("Остановить все сервисы: Ctrl+C", flush=True)
        while True:
            check_processes(processes)
            time.sleep(0.4)
    except KeyboardInterrupt:
        print("\nОстановка PizzaFlow...", flush=True)
    except RedisError:
        print(
            "Redis недоступен. Запусти Redis и проверь REDIS_URL в .env.",
            file=sys.stderr,
        )
        return 1
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Ошибка запуска: {exc}", file=sys.stderr)
        return 1
    finally:
        stopping.set()
        deadline = time.monotonic() + 8
        for process in reversed(processes):
            process.join(timeout=max(0, deadline - time.monotonic()))
            if process.is_alive():
                process.kill()
                process.join()
    return 0


if __name__ == "__main__":
    sys.exit(main())
