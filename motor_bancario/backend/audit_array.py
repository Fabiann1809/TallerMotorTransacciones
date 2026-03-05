"""
Fixed-size circular buffer for auditing failed transactions.
"""

from typing import Any

from backend.models import Transaction


class AuditArray:
    """
    Circular buffer of fixed capacity for storing failed transactions.
    """

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("Capacity must be a positive integer.")
        self._capacity = capacity
        self._buffer: list[Transaction | None] = [None] * capacity
        self._head: int = 0
        self._size: int = 0
        self._overwrite_count: int = 0

    def register_failure(self, transaction: Transaction) -> None:
        """Register a failed transaction in the audit buffer.
        If the buffer is full, the oldest entry is overwritten."""
        if self._size == self._capacity:
            self._overwrite_count += 1
        self._buffer[self._head] = transaction
        self._head = (self._head + 1) % self._capacity
        if self._size < self._capacity:
            self._size += 1

    def get_all(self) -> list[Transaction]:
        """Return all stored transactions in chronological order,
        from oldest to newest."""
        if self._size == 0:
            return []
        result: list[Transaction] = []
        start = (self._head - self._size + self._capacity) % self._capacity
        for _ in range(self._size):
            result.append(self._buffer[start])
            start = (start + 1) % self._capacity
        return result

    def is_full(self) -> bool:
        """Return True if the buffer has reached its maximum capacity."""
        return self._size == self._capacity

    def get_occupation_percentage(self) -> float:
        """Return the current occupation of the buffer as a percentage
        between 0.0 and 100.0."""
        if self._capacity == 0:
            return 0.0
        return (100.0 * self._size) / self._capacity

    def resize(self, new_capacity: int) -> None:
        """Resize the buffer to a new capacity, preserving existing
        data that fits. Accumulated overwrite history is kept."""
        if new_capacity <= 0:
            raise ValueError("New capacity must be a positive integer.")
        existing = self.get_all()
        self._capacity = new_capacity
        self._buffer = [None] * new_capacity
        self._head = 0
        self._size = 0
        for tx in existing[-new_capacity:]:
            self.register_failure(tx)

    def __len__(self) -> int:
        """Return the current number of elements in the buffer."""
        return self._size

    def __repr__(self) -> str:
        """Return a developer-friendly string representation."""
        return (
            f"AuditArray(capacity={self._capacity}, "
            f"size={self._size}, "
            f"overwrites={self._overwrite_count})"
        )
