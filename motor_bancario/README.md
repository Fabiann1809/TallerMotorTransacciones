# Motor de Transacciones Bancarias

Simulación de un motor de transacciones para cajero automático o pasarela de pagos, desarrollado en **Python** con interfaz gráfica en **Tkinter**. Gestiona el flujo de transacciones en tiempo real usando **colas**, **pilas** y **arrays** de tamaño fijo.

---

## Cómo funciona el motor

### Visión general

1. **Cola (Queue)**  
   Las transacciones que llegan se **encolan**. Si el “servidor” está ocupado, ninguna solicitud se pierde: esperan en la cola hasta ser procesadas.

2. **Pila (Stack)**  
   Cada transacción se ejecuta en **tres pasos**: descontar en origen, validar fondos y acreditar en destino. Si uno falla (en esta simulación, el tercero puede fallar al azar), se usa la **pila de compensación** para **deshacer los pasos en orden inverso** (LIFO).

3. **Array de auditoría**  
   Las **últimas transacciones fallidas** se guardan en un **array circular de tamaño fijo**. Así se puede auditar sin consumir memoria de más.

### Flujo de una transacción

```
[Usuario encola] → Cola → [Motor toma la siguiente]
                              ↓
                    Paso 1: debit_origin     → se apila
                    Paso 2: validate_funds   → se apila
                    Paso 3: credit_destination
                              ↓
                    ¿Falla? (según probabilidad configurada)
                      · SÍ  → Compensar todos los pasos (pop de la pila en orden inverso)
                             → Marcar transacción como fallida
                             → Registrar en array de auditoría
                      · NO  → Vaciar pila (no hay que deshacer nada)
                             → Marcar transacción como completada
```

- **Encolar transacción**: crea la transacción (origen, destino, monto, tipo), construye sus 3 pasos y la **añade al final de la cola**.
- **Procesar siguiente**: **saca una transacción del frente de la cola**, ejecuta los 3 pasos (apilando cada uno). Si el paso 3 “falla”, compensa con la pila, marca fallida y registra en el array de auditoría.
- **Procesar todo**: repite “procesar siguiente” hasta que **la cola quede vacía**.

---

## Cómo ejecutar el proyecto

**Requisito:** Python 3.10 o superior.

Desde la raíz del proyecto (carpeta `motor_bancario`):

```bash
cd motor_bancario
python main.py
```

En PowerShell (Windows):

```powershell
cd motor_bancario; python main.py
```

Se abrirá la ventana de la aplicación con el **Panel de Control**, el **Monitor en tiempo real** y la sección de **Auditoría y métricas**.

---

## Uso de la interfaz

### Panel de control (izquierda)

- **Cuenta Origen**, **Cuenta Destino**, **Monto**, **Tipo** (Transferencia, Retiro, Depósito).  
- **Encolar transacción**: añade una nueva transacción a la cola.
- **Probabilidad de fallo (%)**: control deslizante 0–100 %. Cuanto más alto, más a menudo fallará el paso 3 (acreditar) y se verá la **compensación** y la **auditoría**.
- **Tamaño del buffer de auditoría**: número de últimas fallidas que se conservan (y botón **Cambiar**).
- **Procesar siguiente**: procesa solo la primera transacción de la cola.
- **Procesar todo**: procesa todas las transacciones encoladas de una vez.

### Monitor en tiempo real (centro)

- **Cola de transacciones**: lista de transacciones en espera (ID, tipo, monto, cuenta origen, estado).
- **Log de compensación**: líneas con fecha/hora, nombre del paso y resultado cuando se deshace un paso (ej. “compensado”).

### Auditoría y métricas (derecha)

- **Transacciones fallidas**: tabla con las últimas N fallidas (ID, tipo, monto, motivo, fecha/hora).
- **Métricas en tiempo real**: total encoladas, total procesadas, tiempo promedio de espera, longitud máxima de la cola, total de compensaciones, promedio de pasos deshechos, tasa de éxito/fallo (%), ocupación del buffer de auditoría.
- **Actualizar métricas**: refresca los valores mostrados.

---

## Cómo hacer que “falle” el sistema (ver compensación y auditoría)

El fallo es **simulado** en el **paso 3** (acreditar en destino):

1. Sube el control **Probabilidad de fallo (%)** (por ejemplo a **80** o **100**).
2. Encola varias transacciones (Cuenta Origen, Destino, Monto, Tipo → **Encolar transacción**).
3. Pulsa **Procesar siguiente** o **Procesar todo**.

Con probabilidad alta verás:

- Mensajes de transacción **fallida**.
- **Log de compensación** con los pasos deshechos (debit_origin, validate_funds, credit_destination en orden inverso).
- **Transacciones fallidas** en la tabla de auditoría y métricas de **tasa de fallo** y **compensaciones** actualizadas.

Con **0 %** de probabilidad de fallo, las transacciones deberían completarse siempre sin compensación.

---

## Estructura del proyecto

```
motor_bancario/
├── backend/
│   ├── __init__.py
│   ├── models.py           # TransactionStep, Transaction
│   ├── transaction_queue.py   # Cola (deque)
│   ├── compensation_stack.py  # Pila de compensación
│   ├── audit_array.py         # Array circular de fallidas
│   └── engine.py              # Motor que orquesta cola, pila y auditoría
├── frontend/
│   └── app.py              # Interfaz Tkinter (BankingApp)
├── main.py                  # Punto de entrada
└── README.md
```

- **Colas** → `transaction_queue.py`: recepción y orden de las transacciones entrantes.
- **Pilas** → `compensation_stack.py`: deshacer pasos en orden inverso cuando algo falla.
- **Arrays** → `audit_array.py`: registro de últimas transacciones fallidas (tamaño fijo).

---

## Resumen

| Requerimiento        | Dónde se usa                          |
|----------------------|----------------------------------------|
| Colas                | Recepción y encolado de transacciones |
| Pilas                | Compensación (deshacer pasos en LIFO)  |
| Arrays (tamaño fijo) | Auditoría de últimas fallidas          |
| Frontend             | Interfaz Tkinter en español            |

El motor simula un flujo real: encolar → procesar paso a paso → compensar si falla → auditar fallidas, todo desde la misma ventana.
