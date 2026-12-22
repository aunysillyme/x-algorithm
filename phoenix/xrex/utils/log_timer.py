# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 X.AI Corp.
import logging
import time
from typing import Any, Callable, Protocol, TypeVar, overload

logger = logging.getLogger(__name__)


def duration(secs: float) -> str:
    neg = "-" if secs < 0 else ""
    secs = abs(secs)

    if secs < 1 and round(secs * 1e3) < 1000:
        fmt = f"{secs * 1e3:.0f}ms"
    elif round(secs, 2) < 60:
        fmt = f"{secs:.2f}s"
    else:
        # Round before splitting so a carry reaches the next minute or hour.
        mins, seconds = divmod(round(secs), 60)
        hours, mins = divmod(mins, 60)
        prefix = f"{hours}h" if hours else ""
        fmt = f"{prefix}{mins}min{seconds}s"

    return f"{neg}{fmt}"


class Timer:
    def __init__(self) -> None:
        self.start = time.time()
        self._start_perf_counter = time.perf_counter()

    def __repr__(self) -> str:
        return duration(self.elapsed())

    def elapsed(self) -> float:
        return time.perf_counter() - self._start_perf_counter

    __float__ = elapsed

    def __rtruediv__(self, dividend):
        return dividend / float(self)


class C(Protocol):
    def __call__(self, *args: Any, **kwargs: Any) -> Any: ...


F = TypeVar("F", bound=C)


@overload
def log_elapsed_time(logger_or_func: logging.Logger) -> Callable[[F], F]: ...


@overload
def log_elapsed_time(logger_or_func: F) -> F: ...


def log_elapsed_time(logger_or_func: logging.Logger | Callable[[F], F]) -> F | Callable[[F], F]:
    def decorator(f: F) -> F:
        def wrap(*args: Any, **kwargs: Any) -> Any:
            timer = Timer()
            try:
                return f(*args, **kwargs)
            finally:
                elapsed = timer.elapsed()
                if elapsed > 0.001:
                    target_logger = (
                        logger_or_func
                        if logger_or_func and not callable(logger_or_func)
                        else logger
                    )
                    target_logger.info(f"{f.__qualname__:s} function took {duration(elapsed)}")

        return wrap

    if callable(logger_or_func):
        return decorator(logger_or_func)
    return decorator
