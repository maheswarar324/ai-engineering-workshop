from dataclasses import dataclass
from time import perf_counter
from uuid import UUID

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult


@dataclass
class ExecutionRecord:
    """Information captured about a model execution."""

    run_id: UUID
    status: str
    duration_seconds: float
    error: str | None = None


class ExecutionTrackingCallback(BaseCallbackHandler):
    """Track chat model execution duration and errors."""

    def __init__(self) -> None:
        self._start_times: dict[UUID, float] = {}
        self.records: list[ExecutionRecord] = []

    def on_chat_model_start(
        self,
        serialized: dict,
        messages: list,
        *,
        run_id: UUID,
        **kwargs,
    ) -> None:
        """Record the start time of a chat model execution."""
        self._start_times[run_id] = perf_counter()

    def on_llm_end(
        self,
        response: LLMResult,
        *,
        run_id: UUID,
        **kwargs,
    ) -> None:
        """Record successful model execution."""
        start_time = self._start_times.pop(run_id, None)

        if start_time is None:
            return

        duration = perf_counter() - start_time

        self.records.append(
            ExecutionRecord(
                run_id=run_id,
                status="success",
                duration_seconds=duration,
            )
        )

    def on_llm_error(
        self,
        error: BaseException,
        *,
        run_id: UUID,
        **kwargs,
    ) -> None:
        """Record failed model execution."""
        start_time = self._start_times.pop(run_id, None)

        if start_time is None:
            return

        duration = perf_counter() - start_time

        self.records.append(
            ExecutionRecord(
                run_id=run_id,
                status="error",
                duration_seconds=duration,
                error=str(error),
            )
        )
