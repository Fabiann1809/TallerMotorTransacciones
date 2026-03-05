"""
Compensation stack for undoing transaction steps in LIFO order.
"""

from typing import Any

from backend.models import TransactionStep


class Stack:
    """
    LIFO stack: push at top, pop from top. Raises ValueError when popping from empty.
    """

    def __init__(self) -> None:
        self._items: list[Any] = []

    def push(self, item: Any) -> None:
        """Add an item to the top of the stack."""
        self._items.append(item)

    def pop(self) -> Any:
        """Remove and return the top element. Raises ValueError if empty."""
        if self.isEmpty():
            raise ValueError("Stack is empty")
        return self._items.pop()

    def isEmpty(self) -> bool:
        """Return True if the stack has no elements."""
        return len(self._items) == 0

    def __len__(self) -> int:
        """Return the current number of elements in the stack."""
        return len(self._items)

    def __repr__(self) -> str:
        """Return a developer-friendly string representation."""
        return f"Stack(size={len(self._items)})"


class CompensationStack:
    """
    Tracks transaction steps for compensation and exposes compensation metrics.
    """

    def __init__(self) -> None:
        self._stack = Stack()
        self.compensated_steps: list[TransactionStep] = []
        self.total_compensations: int = 0

    def push_step(self, step: TransactionStep) -> None:
        """Push a transaction step onto the stack for possible later compensation."""
        self._stack.push(step)

    def compensate_all(self) -> list[TransactionStep]:
        """Pop all steps in LIFO order, mark each as compensated, and return them."""
        compensated: list[TransactionStep] = []
        while not self._stack.isEmpty():
            step = self._stack.pop()
            step.compensate()
            compensated.append(step)
            self.compensated_steps.append(step)
        self.total_compensations += 1
        return compensated

    def get_metrics(self) -> dict[str, Any]:
        """Return total compensations, total steps compensated, and average steps per compensation."""
        total_steps = len(self.compensated_steps)
        avg = total_steps / self.total_compensations if self.total_compensations else 0.0
        return {
            "total_compensations": self.total_compensations,
            "total_steps_compensated": total_steps,
            "average_steps_per_compensation": avg,
        }

    def __len__(self) -> int:
        """Return the number of steps currently on the stack (not yet compensated)."""
        return len(self._stack)

    def __repr__(self) -> str:
        """Return a developer-friendly string representation."""
        return (
            f"CompensationStack(compensations={self.total_compensations}, "
            f"steps_compensated={len(self.compensated_steps)})"
        )
