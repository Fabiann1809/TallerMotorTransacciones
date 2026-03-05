"""
Central transaction engine orchestrating queue, compensation stack and audit.
"""

import random
from datetime import datetime
from typing import Any

from backend.audit_array import AuditArray
from backend.compensation_stack import CompensationStack
from backend.models import Transaction
from backend.transaction_queue import TransactionQueue


class TransactionEngine:
    """
    Orchestrator that connects the transaction queue, compensation stack and audit array.
    """

    def __init__(self, audit_capacity: int = 10, failure_probability: float = 0.3) -> None:
        if audit_capacity <= 0:
            raise ValueError("Audit capacity must be a positive integer.")
        if not 0.0 <= failure_probability <= 1.0:
            raise ValueError("Failure probability must be between 0.0 and 1.0.")
        self._queue = TransactionQueue()
        self._comp_stack = CompensationStack()
        self._audit = AuditArray(audit_capacity)
        self.total_successful: int = 0
        self.total_failed: int = 0
        self._failure_probability = failure_probability
        self._compensation_log: list[dict[str, Any]] = []

    def add_transaction(
        self,
        origin: str,
        destination: str,
        amount: float,
        tx_type: str,
    ) -> Transaction:
        """Create a transaction with the given data, build its steps, enqueue it and return it."""
        transaction = Transaction(origin, destination, amount, tx_type)
        transaction.build_steps()
        self._queue.enqueue(transaction)
        return transaction

    def process_next(self) -> dict[str, Any]:
        """Process the next queued transaction; on simulated failure, compensate and audit. Return result dict."""
        if self._queue.is_empty():
            return {
                "processed": False,
                "message": "empty_queue",
                "transaction": None,
                "compensated_steps": [],
            }
        transaction = self._queue.dequeue()
        transaction.status = "processing"
        compensated_steps: list[Any] = []

        for i, step in enumerate(transaction.steps):
            step.execute()
            self._comp_stack.push_step(step)
            if i == 2:
                if random.random() < self._failure_probability:
                    compensated_steps = self._comp_stack.compensate_all()
                    for s in compensated_steps:
                        self._compensation_log.append({
                            "timestamp": datetime.now().isoformat(),
                            "name": s.name,
                            "result": "compensado",
                        })
                    transaction.mark_failed("Fallo simulado en paso 3 (credit_destination)")
                    self._audit.register_failure(transaction)
                    self.total_failed += 1
                    return {
                        "processed": True,
                        "success": False,
                        "transaction": transaction,
                        "compensated_steps": compensated_steps,
                    }
                break

        while not self._comp_stack._stack.isEmpty():
            self._comp_stack._stack.pop()
        transaction.mark_completed()
        self.total_successful += 1
        return {
            "processed": True,
            "success": True,
            "transaction": transaction,
            "compensated_steps": [],
        }

    def process_all(self) -> list[dict[str, Any]]:
        """Process all transactions in the queue and return list of results."""
        results: list[dict[str, Any]] = []
        while not self._queue.is_empty():
            results.append(self.process_next())
        return results

    def set_failure_probability(self, prob: float) -> None:
        """Set the probability of simulated failure on step 3. Must be between 0.0 and 1.0."""
        if not 0.0 <= prob <= 1.0:
            raise ValueError("Probability must be between 0.0 and 1.0")
        self._failure_probability = prob

    def get_failure_probability(self) -> float:
        """Return the current failure probability (0.0 to 1.0)."""
        return self._failure_probability

    def get_global_metrics(self) -> dict[str, Any]:
        """Return consolidated metrics: queue, compensations, audit occupation, success and failure rates."""
        q_metrics = self._queue.get_metrics()
        s_metrics = self._comp_stack.get_metrics()
        total = self.total_successful + self.total_failed
        success_rate = (100.0 * self.total_successful / total) if total else 0.0
        failure_rate = (100.0 * self.total_failed / total) if total else 0.0
        return {
            **q_metrics,
            **s_metrics,
            "total_successful": self.total_successful,
            "total_failed": self.total_failed,
            "success_rate": success_rate,
            "failure_rate": failure_rate,
            "audit_occupation_percentage": self._audit.get_occupation_percentage(),
        }

    def get_queue_snapshot(self) -> list[Transaction]:
        """Return the list of transactions currently waiting in the queue."""
        return self._queue.get_all()

    def get_compensation_log(self) -> list[dict[str, Any]]:
        """Return the log of compensated steps (timestamp, name, result) for display."""
        return list(self._compensation_log)

    def get_audit_failures(self) -> list[Transaction]:
        """Return all failed transactions stored in the audit buffer, oldest to newest."""
        return self._audit.get_all()

    def set_audit_capacity(self, new_capacity: int) -> None:
        """Resize the audit buffer to the given capacity; existing data that fits is preserved."""
        self._audit.resize(new_capacity)

    def __repr__(self) -> str:
        """Return a developer-friendly string representation."""
        return (
            f"TransactionEngine(successful={self.total_successful}, failed={self.total_failed}, "
            f"queue_size={len(self._queue)})"
        )
