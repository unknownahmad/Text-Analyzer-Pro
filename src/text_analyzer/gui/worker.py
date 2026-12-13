"""Thread-safe background task runner for GUI operations."""

import queue
import threading
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class TaskResult:
    """Result container delivered from a worker thread to the GUI."""

    task_name: str
    payload: Any = None
    error: Exception | None = None


class BackgroundTaskRunner:
    """Run blocking work on a daemon thread and deliver results via a queue."""

    def __init__(self) -> None:
        self._queue: queue.Queue[TaskResult] = queue.Queue()
        self._lock = threading.Lock()
        self._busy = False
        self._stopped = threading.Event()

    @property
    def is_busy(self) -> bool:
        """Return True while a task is running or has an unconsumed result."""
        with self._lock:
            if self._stopped.is_set():
                return False
            return self._busy or not self._queue.empty()

    def submit(self, task_name: str, fn: Callable[[], Any]) -> bool:
        """Schedule a callable on a daemon thread if no task or pending result is active."""
        with self._lock:
            if self._busy or not self._queue.empty() or self._stopped.is_set():
                return False
            self._busy = True

        def _worker() -> None:
            result: TaskResult
            try:
                payload = fn()
                result = TaskResult(task_name=task_name, payload=payload)
            except Exception as exc:
                result = TaskResult(task_name=task_name, error=exc)
            finally:
                with self._lock:
                    if not self._stopped.is_set():
                        self._queue.put(result)
                    self._busy = False

        thread = threading.Thread(target=_worker, name=f"gui-{task_name}", daemon=True)
        thread.start()
        return True

    def poll(self) -> TaskResult | None:
        """Return the next completed task result without blocking, or None."""
        with self._lock:
            if self._stopped.is_set():
                return None
            try:
                return self._queue.get_nowait()
            except queue.Empty:
                return None

    def stop(self) -> None:
        """Mark the runner stopped and discard any queued or future completions."""
        with self._lock:
            self._stopped.set()
            while not self._queue.empty():
                try:
                    self._queue.get_nowait()
                except queue.Empty:
                    break
