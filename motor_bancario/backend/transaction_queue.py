"""
Transaction queue implemented with collections.deque and metrics.
"""

import time
from collections import deque
from typing import Any

from backend.models import Transaction


class TransactionQueue:
    """
    FIFO queue for transactions with enqueue timestamps and wait-time metrics.
    """

    def __init__(self) -> None:
        self._queue: deque[Transaction] = deque()
        self.total_enqueued: int = 0
        self.total_processed: int = 0
        self.max_length_reached: int = 0
        self._enqueue_times: dict[str, float] = {}
        self._wait_times: list[float] = []

    def enqueue(self, transaction: Transaction) -> None:
        """Add a transaction to the back of the queue and record its enqueue time."""
        if transaction is None:
            raise ValueError("Transaction must not be None.")
        self._queue.append(transaction)
        self._enqueue_times[transaction.transaction_id] = time.time()
        self.total_enqueued += 1
        if len(self._queue) > self.max_length_reached:
            self.max_length_reached = len(self._queue)

    def dequeue(self) -> Transaction:
        """Remove and return the front transaction. Raises IndexError if empty."""
        if not self._queue:
            raise IndexError("Queue is empty")
        transaction = self._queue.popleft()
        enq_time = self._enqueue_times.pop(transaction.transaction_id, time.time())
        wait_time = time.time() - enq_time
        self._wait_times.append(wait_time)
        self.total_processed += 1
        return transaction

    def is_empty(self) -> bool:
        """Return True if the queue has no elements."""
        return len(self._queue) == 0

    def size(self) -> int:
        """Return the current number of elements in the queue."""
        return len(self._queue)

    def peek(self) -> Transaction | None:
        """Return the front element without removing it, or None if empty."""
        if not self._queue:
            return None
        return self._queue[0]

    def get_all(self) -> list[Transaction]:
        """Return a snapshot of current queue contents without modifying the queue."""
        return list(self._queue)

    def get_metrics(self) -> dict[str, Any]:
        """Return enqueued/processed counts, max length, average wait time, and current size."""
        avg_wait = (
            sum(self._wait_times) / len(self._wait_times)
            if self._wait_times
            else 0.0
        )
        return {
            "total_enqueued": self.total_enqueued,
            "total_processed": self.total_processed,
            "max_length_reached": self.max_length_reached,
            "average_wait_time_seconds": avg_wait,
            "current_size": self.size(),
        }

    def __len__(self) -> int:
        """Return the current number of elements in the queue."""
        return len(self._queue)

    def __repr__(self) -> str:
        """Return a developer-friendly string representation."""
        return (
            f"TransactionQueue(size={len(self._queue)}, "
            f"enqueued={self.total_enqueued}, processed={self.total_processed})"
        )
