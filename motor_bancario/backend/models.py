"""
Domain models for the banking transaction motor.
"""

import uuid
from datetime import datetime
from typing import Any


class TransactionStep:
    """
    A single reversible step within a transaction (e.g. debit, validate, credit).
    """

    def __init__(
        self,
        name: str,
        amount: float,
        step_id: str | None = None,
    ) -> None:
        if amount < 0:
            raise ValueError("Amount must be non-negative.")
        self.step_id = step_id or str(uuid.uuid4())
        self.name = name
        self.status = "pending"
        self.amount = amount
        self.timestamp = datetime.now()

    def execute(self) -> bool:
        """Mark the step as executed. Returns True."""
        self.status = "executed"
        return True

    def compensate(self) -> bool:
        """Mark the step as compensated. Returns True."""
        self.status = "compensated"
        return True

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary with all attributes (step_id, name, status, amount, timestamp)."""
        return {
            "step_id": self.step_id,
            "name": self.name,
            "status": self.status,
            "amount": self.amount,
            "timestamp": self.timestamp.isoformat(),
        }

    def __repr__(self) -> str:
        """Return a developer-friendly string representation."""
        return f"TransactionStep(name={self.name!r}, status={self.status}, amount={self.amount})"


class Transaction:
    """
    A full transaction with origin, destination, amount, type and reversible steps.
    """

    def __init__(
        self,
        origin_account: str,
        destination_account: str,
        amount: float,
        transaction_type: str,
        transaction_id: str | None = None,
    ) -> None:
        if amount < 0:
            raise ValueError("Amount must be non-negative.")
        self.transaction_id = transaction_id or str(uuid.uuid4())
        self.origin_account = origin_account
        self.destination_account = destination_account
        self.amount = amount
        self.transaction_type = transaction_type
        self.status = "pending"
        self.steps: list[TransactionStep] = []
        self.created_at = datetime.now()
        self.processed_at: datetime | None = None
        self.error_reason: str | None = None

    def build_steps(self) -> None:
        """Create and assign the three fixed steps: debit_origin, validate_funds, credit_destination."""
        self.steps = [
            TransactionStep("debit_origin", self.amount),
            TransactionStep("validate_funds", self.amount),
            TransactionStep("credit_destination", self.amount),
        ]

    def mark_completed(self) -> None:
        """Mark the transaction as completed and set processed_at to the current time."""
        self.status = "completed"
        self.processed_at = datetime.now()

    def mark_failed(self, reason: str) -> None:
        """Mark the transaction as failed and store the given reason."""
        self.status = "failed"
        self.error_reason = reason

    def to_dict(self) -> dict[str, Any]:
        """Return a complete dictionary including all attributes and steps."""
        return {
            "transaction_id": self.transaction_id,
            "origin_account": self.origin_account,
            "destination_account": self.destination_account,
            "amount": self.amount,
            "transaction_type": self.transaction_type,
            "status": self.status,
            "steps": [s.to_dict() for s in self.steps],
            "created_at": self.created_at.isoformat(),
            "processed_at": self.processed_at.isoformat() if self.processed_at else None,
            "error_reason": self.error_reason,
        }

    def __repr__(self) -> str:
        """Return a developer-friendly string representation."""
        short_id = self.transaction_id[:8] if len(self.transaction_id) >= 8 else self.transaction_id
        return (
            f"Transaction(id={short_id!r}, type={self.transaction_type!r}, "
            f"status={self.status}, amount={self.amount})"
        )
