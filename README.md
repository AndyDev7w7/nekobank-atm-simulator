# NekoBank ATM Simulator

Simulador local de cajero automatico y banca digital construido con FastAPI,
SQLite y frontend vanilla. Incluye login demo, operaciones bancarias basicas,
historial, recibos, persistencia real, documentacion y tests.

## Screenshots

Agrega capturas en esta seccion cuando publiques el repositorio:

- Login de NekoBank ATM.
- Dashboard con saldo y ultimos movimientos.
- Recibo despues de una transferencia.

## Que demuestra tecnicamente

- API REST con Python y FastAPI.
- Base de datos SQLite persistente en archivo local.
- Seed idempotente de cuentas demo.
- PIN hasheado con PBKDF2, no texto plano.
- Validaciones de negocio en backend y frontend.
- Transferencias atomicas con transacciones de base de datos.
- Frontend responsive con HTML, CSS y JavaScript vanilla.
- Documentacion tecnica en Markdown y Word.
- Tests automaticos con pytest.

## Features

- Login con numero de cuenta y PIN.
- Bloqueo despues de 3 intentos fallidos.
- Dashboard con usuario, cuenta, saldo, estado y acciones.
- Consulta de saldo.
- Depositos.
- Retiros con validacion de fondos.
- Transferencias entre cuentas demo.
- Historial de movimientos.
- Recibo por transaccion.
- Botones para imprimir o guardar recibo como texto.
- Persistencia entre reinicios del backend y de la PC.

## Tecnologias usadas

- Backend: Python + FastAPI.
- Base de datos: SQLite.
- Frontend: HTML, CSS y JavaScript vanilla.
- Documentacion Word: python-docx.
- Tests: pytest + FastAPI TestClient.

## Instalacion

```bash
git clone <tu-repositorio>
cd nekobank-atm-simulator
pip install -r requirements.txt
```

## Ejecucion

```bash
python run.py
```

Abre la aplicacion en:

```txt
http://127.0.0.1:8000
```

Si el puerto `8000` esta ocupado, puedes usar otro:

```bash
set PORT=8010
python run.py
```

`python run.py` crea la base de datos si no existe, ejecuta el seed demo sin
borrar datos existentes e inicia el servidor FastAPI.

## Cuentas demo

| Cuenta | Usuario | PIN | Saldo inicial |
|---|---|---:|---:|
| 100001 | Aiden Dor | 1234 | 2500000 |
| 100002 | Fetuccini Guardian | 2222 | 900000 |
| 100003 | Polar Sentinel | 3333 | 1200000 |
| 100004 | Aiko System | 4444 | 5000000 |

Los PIN se guardan hasheados en SQLite usando PBKDF2.

## Endpoints principales

| Metodo | Endpoint | Uso |
|---|---|---|
| GET | `/api/health` | Estado de la app y base de datos |
| POST | `/api/auth/login` | Login demo |
| POST | `/api/auth/logout` | Cerrar sesion |
| GET | `/api/me` | Datos de la cuenta autenticada |
| GET | `/api/balance` | Saldo actual |
| POST | `/api/deposit` | Depositar dinero |
| POST | `/api/withdraw` | Retirar dinero |
| POST | `/api/transfer` | Transferir a otra cuenta |
| GET | `/api/transactions` | Historial |
| GET | `/api/receipt/{transaction_id}` | Recibo |

Consulta `docs/api-reference.md` para cuerpos, respuestas y errores.

## Estructura de carpetas

```txt
nekobank-atm-simulator/
|-- README.md
|-- requirements.txt
|-- run.py
|-- backend/
|   |-- main.py
|   |-- database.py
|   |-- models.py
|   |-- schemas.py
|   |-- security.py
|   |-- seed.py
|   |-- routes/
|   |-- services/
|   `-- data/
|-- frontend/
|   |-- index.html
|   |-- styles.css
|   `-- app.js
|-- tests/
|-- docs/
`-- scripts/
```

## Persistencia

La base de datos se guarda por defecto en:

```txt
backend/data/nekobank.db
```

El servidor no borra la base al iniciar. El seed es idempotente: crea cuentas
demo solo si no existen, no duplica cuentas, no reinicia saldos, no desbloquea
cuentas y no elimina historial.

Si necesitas usar otra ruta local para pruebas:

```bash
set NEKOBANK_DB_PATH=C:\ruta\nekobank-dev.db
python run.py
```

En macOS/Linux:

```bash
NEKOBANK_DB_PATH=/tmp/nekobank-dev.db python run.py
```

## Nota sobre API keys y secrets

> Este proyecto no usa API keys ni servicios externos. Todo corre localmente con SQLite y datos demo. Por eso la version publica del repositorio es funcional sin secrets privados.

No hay `.env` obligatorio. No se requiere hosting, cuentas externas, tarjetas ni
variables privadas para ejecutar la aplicacion.

## Nota de seguridad

> Este proyecto es una demo educativa de portafolio. No esta disenado para produccion bancaria real.

Las sesiones son tokens demo guardados en memoria del backend. Son suficientes
para una simulacion local, pero no sustituyen autenticacion, autorizacion,
rotacion de tokens, auditoria ni controles bancarios reales.

## Tests automaticos

```bash
pytest
```

Los tests usan una base SQLite temporal por variable `NEKOBANK_DB_PATH`, por lo
que no modifican la base local principal.

## Casos de prueba cubiertos

- Login correcto.
- Login incorrecto.
- Bloqueo tras 3 intentos fallidos.
- Deposito valido.
- Deposito invalido.
- Retiro valido.
- Retiro con saldo insuficiente.
- Transferencia valida.
- Transferencia a cuenta inexistente.
- Historial actualizado despues de una operacion.

## Verificar persistencia

1. Ejecuta `python run.py`.
2. Inicia sesion con `100001 / 1234`.
3. Deposita, retira o transfiere fondos.
4. Deten el servidor con `CTRL+C`.
5. Ejecuta otra vez `python run.py`.
6. Entra con la misma cuenta y revisa que saldo e historial se mantengan.
7. Reinicia la PC y repite los pasos 5 y 6.

## Roadmap

- Crear usuarios desde UI.
- Exportar historial a CSV.
- Limites diarios reales por fecha.
- Recuperacion/desbloqueo administrado.
- Auditoria avanzada.
- Modo multi-moneda.
- Mayor cobertura de tests de concurrencia.

## Estado del proyecto

Version funcional local para portafolio y pruebas comparativas de agentes de IA.
No requiere secretos privados y esta lista para subirse a GitHub.
