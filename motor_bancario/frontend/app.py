"""
Tkinter GUI for the banking transaction motor. All user-facing text in Spanish.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext


# Map internal transaction types to Spanish labels and vice versa
TX_TYPE_TO_SPANISH = {
    "transfer": "Transferencia",
    "withdrawal": "Retiro",
    "deposit": "Depósito",
}
SPANISH_TO_TX_TYPE = {v: k for k, v in TX_TYPE_TO_SPANISH.items()}

STATUS_TO_SPANISH = {
    "pending": "En espera",
    "processing": "En proceso",
    "completed": "Completada",
    "failed": "Fallida",
}


class BankingApp(tk.Tk):
    """
    Main application window: three-column layout with control, monitor and audit.
    """

    def __init__(self, engine) -> None:
        super().__init__()
        self.engine = engine
        self.title("Motor de Transacciones Bancarias")
        self.geometry("1200x700")
        self._build_ui()

    def _build_ui(self) -> None:
        """Build the three-column layout."""
        main = ttk.Frame(self, padding=10)
        main.grid(row=0, column=0, sticky="nsew")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        main.columnconfigure(0, weight=1)
        main.columnconfigure(1, weight=2)
        main.columnconfigure(2, weight=1)
        main.rowconfigure(0, weight=1)

        # Columna izquierda — Panel de Control
        left = ttk.LabelFrame(main, text="Panel de Control", padding=8)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        self._build_control_panel(left)

        # Columna central — Monitor en Tiempo Real
        center = ttk.LabelFrame(main, text="Monitor en Tiempo Real", padding=8)
        center.grid(row=0, column=1, sticky="nsew", padx=5)
        self._build_monitor(center)

        # Columna derecha — Auditoría y Métricas
        right = ttk.LabelFrame(main, text="Auditoría y Métricas", padding=8)
        right.grid(row=0, column=2, sticky="nsew", padx=(5, 0))
        self._build_audit_metrics(right)

    def _build_control_panel(self, parent: ttk.Frame) -> None:
        """Build left column: title, form, config, process buttons."""
        ttk.Label(parent, text="Motor de Transacciones Bancarias", font=("", 12, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 10)
        )

        ttk.Label(parent, text="Cuenta Origen:").grid(row=1, column=0, sticky="w", pady=2)
        self.origin_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.origin_var, width=18).grid(row=1, column=1, pady=2)

        ttk.Label(parent, text="Cuenta Destino:").grid(row=2, column=0, sticky="w", pady=2)
        self.dest_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.dest_var, width=18).grid(row=2, column=1, pady=2)

        ttk.Label(parent, text="Monto:").grid(row=3, column=0, sticky="w", pady=2)
        self.amount_var = tk.StringVar()
        ttk.Entry(parent, textvariable=self.amount_var, width=18).grid(row=3, column=1, pady=2)

        ttk.Label(parent, text="Tipo:").grid(row=4, column=0, sticky="w", pady=2)
        self.tx_type_var = tk.StringVar(value="Transferencia")
        self.tx_type_menu = ttk.OptionMenu(
            parent,
            self.tx_type_var,
            "Transferencia",
            "Transferencia",
            "Retiro",
            "Depósito",
        )
        self.tx_type_menu.grid(row=4, column=1, sticky="ew", pady=2)

        ttk.Button(parent, text="Encolar Transacción", command=self._on_enqueue).grid(
            row=5, column=0, columnspan=2, pady=8
        )

        ttk.Separator(parent, orient="horizontal").grid(row=6, column=0, columnspan=2, sticky="ew", pady=8)

        ttk.Label(parent, text="Probabilidad de Fallo (%):").grid(row=7, column=0, sticky="w", pady=2)
        self.failure_prob_var = tk.DoubleVar(value=30.0)
        self.failure_scale = ttk.Scale(
            parent, from_=0, to=100, variable=self.failure_prob_var, length=150, command=self._on_failure_scale
        )
        self.failure_scale.grid(row=7, column=1, pady=2)
        self.failure_label = ttk.Label(parent, text="30 %")
        self.failure_label.grid(row=8, column=1, sticky="w")

        ttk.Label(parent, text="Tamaño buffer auditoría:").grid(row=9, column=0, sticky="w", pady=2)
        self.audit_cap_var = tk.StringVar(value="10")
        cap_frame = ttk.Frame(parent)
        cap_frame.grid(row=9, column=1, sticky="w", pady=2)
        ttk.Entry(cap_frame, textvariable=self.audit_cap_var, width=6).pack(side="left")
        ttk.Button(cap_frame, text="Cambiar", command=self._on_resize_audit).pack(side="left", padx=4)

        ttk.Separator(parent, orient="horizontal").grid(row=10, column=0, columnspan=2, sticky="ew", pady=8)

        ttk.Button(parent, text="Procesar Siguiente", command=self._on_process_next).grid(
            row=11, column=0, columnspan=2, pady=4
        )
        ttk.Button(parent, text="Procesar Todo", command=self._on_process_all).grid(
            row=12, column=0, columnspan=2, pady=4
        )

    def _on_failure_scale(self, value: str) -> None:
        """Update failure probability from scale (0-100) and label."""
        try:
            p = float(value)
            self.engine.set_failure_probability(p / 100.0)
            self.failure_label.config(text=f"{int(round(p))} %")
        except ValueError:
            pass

    def _on_enqueue(self) -> None:
        """Enqueue a new transaction from form."""
        origin = self.origin_var.get().strip()
        dest = self.dest_var.get().strip()
        amount_str = self.amount_var.get().strip().replace(",", ".")
        if not origin or not dest:
            messagebox.showwarning("Aviso", "Cuenta Origen y Cuenta Destino son obligatorios.")
            return
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError("Monto debe ser positivo")
        except ValueError:
            messagebox.showerror("Error", "Monto debe ser un número positivo.")
            return
        tx_type_display = self.tx_type_var.get()
        tx_type = SPANISH_TO_TX_TYPE.get(tx_type_display, "transfer")
        self.engine.add_transaction(origin, dest, amount, tx_type)
        self.refresh_ui()
        messagebox.showinfo("OK", "Transacción encolada correctamente.")

    def _on_resize_audit(self) -> None:
        """Resize audit buffer from entry."""
        try:
            cap = int(self.audit_cap_var.get())
            if cap < 1:
                raise ValueError("Debe ser >= 1")
            self.engine.set_audit_capacity(cap)
            self.refresh_ui()
            messagebox.showinfo("OK", f"Buffer de auditoría configurado a {cap}.")
        except ValueError as e:
            messagebox.showerror("Error", "Tamaño del buffer debe ser un entero positivo.")

    def _on_process_next(self) -> None:
        """Process next transaction and refresh UI."""
        result = self.engine.process_next()
        self.refresh_ui()
        if not result.get("processed"):
            messagebox.showinfo("Info", "No hay transacciones en cola.")
            return
        if result.get("success"):
            messagebox.showinfo("Éxito", "Transacción procesada correctamente.")
        else:
            messagebox.showwarning("Fallido", "La transacción falló y se aplicó compensación.")

    def _on_process_all(self) -> None:
        """Process all queued transactions and refresh UI."""
        results = self.engine.process_all()
        self.refresh_ui()
        ok = sum(1 for r in results if r.get("success"))
        fail = len(results) - ok
        messagebox.showinfo(
            "Procesamiento completo",
            f"Procesadas: {len(results)}. Éxitos: {ok}. Fallos: {fail}.",
        )

    def _build_monitor(self, parent: ttk.Frame) -> None:
        """Build center column: queue listbox/treeview and compensation log."""
        ttk.Label(parent, text="Cola de Transacciones").grid(row=0, column=0, sticky="w")
        cols = ("ID", "Tipo", "Monto", "Cuenta Origen", "Estado")
        self.queue_tree = ttk.Treeview(parent, columns=cols, show="headings", height=8)
        for c in cols:
            self.queue_tree.heading(c, text=c)
            self.queue_tree.column(c, width=100)
        self.queue_tree.grid(row=1, column=0, sticky="nsew", pady=4)
        parent.rowconfigure(1, weight=1)
        parent.columnconfigure(0, weight=1)
        sb1 = ttk.Scrollbar(parent, orient="vertical", command=self.queue_tree.yview)
        sb1.grid(row=1, column=1, sticky="ns")
        self.queue_tree.configure(yscrollcommand=sb1.set)

        ttk.Label(parent, text="Log de Compensación").grid(row=2, column=0, sticky="w", pady=(12, 0))
        self.comp_log_text = scrolledtext.ScrolledText(parent, height=10, width=50, state="disabled")
        self.comp_log_text.grid(row=3, column=0, sticky="nsew", pady=4)
        parent.rowconfigure(3, weight=1)

    def _build_audit_metrics(self, parent: ttk.Frame) -> None:
        """Build right column: failed transactions treeview and metrics labels."""
        ttk.Label(parent, text="Transacciones Fallidas (Auditoría)").grid(row=0, column=0, sticky="w")
        cols = ("ID", "Tipo", "Monto", "Motivo", "Fecha/Hora")
        self.audit_tree = ttk.Treeview(parent, columns=cols, show="headings", height=6)
        for c in cols:
            self.audit_tree.heading(c, text=c)
            self.audit_tree.column(c, width=80)
        self.audit_tree.grid(row=1, column=0, sticky="nsew", pady=4)
        sb2 = ttk.Scrollbar(parent, orient="vertical", command=self.audit_tree.yview)
        sb2.grid(row=1, column=1, sticky="ns")
        self.audit_tree.configure(yscrollcommand=sb2.set)

        ttk.Label(parent, text="Métricas en Tiempo Real").grid(row=2, column=0, sticky="w", pady=(12, 0))
        self.metrics_frame = ttk.Frame(parent)
        self.metrics_frame.grid(row=3, column=0, sticky="nsew", pady=4)
        self.metric_labels = {}
        metrics_keys = [
            "total_enqueued",
            "total_processed",
            "average_wait_time_seconds",
            "max_length_reached",
            "total_compensations",
            "average_steps_per_compensation",
            "success_rate",
            "failure_rate",
            "audit_occupation_percentage",
        ]
        labels_es = [
            "Total encoladas",
            "Total procesadas",
            "Tiempo promedio de espera (s)",
            "Longitud máxima de cola",
            "Total compensaciones",
            "Promedio pasos deshechos",
            "Tasa de éxito (%)",
            "Tasa de fallo (%)",
            "Ocupación buffer auditoría (%)",
        ]
        for i, (key, label_es) in enumerate(zip(metrics_keys, labels_es)):
            ttk.Label(self.metrics_frame, text=label_es + ":").grid(row=i, column=0, sticky="w", pady=1)
            self.metric_labels[key] = ttk.Label(self.metrics_frame, text="0")
            self.metric_labels[key].grid(row=i, column=1, sticky="w", padx=8, pady=1)
        ttk.Button(parent, text="Actualizar Métricas", command=self.refresh_ui).grid(
            row=4, column=0, pady=8
        )

    def refresh_ui(self) -> None:
        """Refresh all widgets with current engine state."""
        # Sync failure probability scale label
        p = self.engine.get_failure_probability() * 100
        self.failure_prob_var.set(p)
        self.failure_label.config(text=f"{int(round(p))} %")

        # Queue
        for item in self.queue_tree.get_children():
            self.queue_tree.delete(item)
        for tx in self.engine.get_queue_snapshot():
            short_id = tx.transaction_id[:8] if len(tx.transaction_id) >= 8 else tx.transaction_id
            tipo = TX_TYPE_TO_SPANISH.get(tx.transaction_type, tx.transaction_type)
            self.queue_tree.insert(
                "",
                "end",
                values=(
                short_id,
                tipo,
                f"{tx.amount:.2f}",
                tx.origin_account,
                STATUS_TO_SPANISH.get(tx.status, tx.status),
            ),
            )

        # Compensation log
        self.comp_log_text.config(state="normal")
        self.comp_log_text.delete("1.0", tk.END)
        for entry in self.engine.get_compensation_log():
            line = f"{entry.get('timestamp', '')} | {entry.get('name', '')} | {entry.get('result', '')}\n"
            self.comp_log_text.insert(tk.END, line)
        self.comp_log_text.config(state="disabled")

        # Audit (failed)
        for item in self.audit_tree.get_children():
            self.audit_tree.delete(item)
        for tx in self.engine.get_audit_failures():
            short_id = tx.transaction_id[:8] if len(tx.transaction_id) >= 8 else tx.transaction_id
            tipo = TX_TYPE_TO_SPANISH.get(tx.transaction_type, tx.transaction_type)
            fecha = tx.processed_at.strftime("%Y-%m-%d %H:%M") if tx.processed_at else tx.created_at.strftime("%Y-%m-%d %H:%M")
            self.audit_tree.insert(
                "",
                "end",
                values=(
                    short_id,
                    tipo,
                    f"{tx.amount:.2f}",
                    tx.error_reason or "",
                    fecha,
                ),
            )

        # Metrics
        m = self.engine.get_global_metrics()
        for key, lbl in self.metric_labels.items():
            val = m.get(key, 0)
            if isinstance(val, float):
                lbl.config(text=f"{val:.2f}")
            else:
                lbl.config(text=str(val))
