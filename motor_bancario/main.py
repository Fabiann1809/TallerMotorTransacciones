"""
Entry point for the Banking Transaction Motor application.
"""

from backend.engine import TransactionEngine
from frontend.app import BankingApp


def main() -> None:
    """Create engine with audit capacity 10, create app, run main loop."""
    engine = TransactionEngine(audit_capacity=10)
    app = BankingApp(engine)
    app.mainloop()


if __name__ == "__main__":
    main()
