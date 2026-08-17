import inspect
from functools import wraps
from time import perf_counter
from loger import logger

_SEP = "=" * 60

_SUCCESS_MSG = (
    f"{_SEP}\n"
    "Tool Name       : %s\n"
    "Arguments       : args=%s kwargs=%s\n"
    "Request Status  : SUCCESS\n"
    "Execution Time  : %.3f seconds\n"
    f"{_SEP}"
)

_FAILURE_MSG = (
    f"{_SEP}\n"
    "Tool Name       : %s\n"
    "Arguments       : args=%s kwargs=%s\n"
    "Request Status  : FAILED (%s)\n"
    "Execution Time  : %.3f seconds\n"
    f"{_SEP}"
)


def logging_middleware(func):
    """
    Middleware that logs:
        • Tool name
        • Arguments
        • Success/Failure
        • Execution time
    """

    func_name = func.__qualname__

    log_info = logger.info
    log_exc = logger.exception

    is_async = inspect.iscoroutinefunction(func)

    if is_async:

        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start = perf_counter()

            try:
                result = await func(*args, **kwargs)
            except Exception as exc:
                log_exc(
                    _FAILURE_MSG,
                    func_name,
                    args,
                    kwargs,
                    exc,
                    perf_counter() - start,
                )
                raise

            log_info(
                _SUCCESS_MSG,
                func_name,
                args,
                kwargs,
                perf_counter() - start,
            )

            return result

        return async_wrapper

    @wraps(func)
    def sync_wrapper(*args, **kwargs):
        start = perf_counter()

        try:
            result = func(*args, **kwargs)
        except Exception as exc:
            log_exc(
                _FAILURE_MSG,
                func_name,
                args,
                kwargs,
                exc,
                perf_counter() - start,
            )
            raise

        log_info(
            _SUCCESS_MSG,
            func_name,
            args,
            kwargs,
            perf_counter() - start,
        )

        return result

    return sync_wrapper