import logging
from time import perf_counter

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers.category import router as category_router
from app.api.routers.task import router as task_router
from app.core.config import get_settings
from app.core.logging import configure_logging

# @asynccontextmanager
# async def lifespan(_: FastAPI):
#     Base.metadata.create_all(bind=engine)
#     yield

configure_logging()
logger = logging.getLogger("app.middleware")
settings = get_settings()


app = FastAPI(lifespan=None)
request_count = 0


app.add_middleware(
    CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"]
)


@app.middleware("http")
async def add_request_number_header(request: Request, call_next):
    global request_count
    request_count += 1

    response: Response = await call_next(request)

    response.headers["X-Request-Number"] = str(request_count)

    return response


# Декоратор, который регистрирует функцию ниже как middleware для HTTP-запросов.
# Это значит, что функция будет перехватывать каждый запрос
# до и после обработки эндпоинтом.
@app.middleware("http")
async def log_requests(request: Request, call_next) -> Response:
    """
    Middleware для логирования всех входящих
    HTTP-запросов и замера времени их выполнения.
    """
    # Фиксируем время начала обработки запроса (высокоточный таймер).
    started_at = perf_counter()

    try:
        # Передаем запрос дальше по цепочке (в сам эндпоинт) и ждем ответа.
        # Если эндпоинт выполнится успешно, результат сохранится в переменной response.
        response: Response = await call_next(request)
    except Exception:
        # Если в эндпоинте произошло исключение (ошибка), мы попадаем сюда.

        # Считаем, сколько миллисекунд прошло с момента старта до возникновения ошибки.
        duration_ms = (perf_counter() - started_at) * 1000

        # Логируем ошибку с уровнем ERROR
        # (logger.exception автоматически добавит traceback).
        # В сообщение подставляются метод запроса, путь и время выполнения.
        logger.exception(
            "Request failed: %s %s completed_in=%.2fms",
            request.method,
            request.url.path,
            duration_ms,
        )

        # Пробрасываем исключение дальше (raise), чтобы FastAPI/Starlette
        # вернул клиенту корректный ответ об ошибке
        # (например, 500), а не просто "проглотил" её.
        raise

    # Если ошибки не было, считаем общее время выполнения запроса в миллисекундах.
    duration_ms = (perf_counter() - started_at) * 1000

    # Логируем успешный запрос с уровнем INFO.
    # Выводим: метод, путь, HTTP-код ответа и
    # время выполнения (округленное до 2 знаков).
    logger.info(
        "%s %s -> %s (%.2f ms)",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )

    # Возвращаем ответ клиенту.
    return response


app.include_router(router=task_router)
app.include_router(router=category_router)
