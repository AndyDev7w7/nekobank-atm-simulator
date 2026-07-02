# Database Schema - NekoBank ATM

La base de datos usa SQLite y se guarda en:

```txt
backend/data/nekobank.db
```

Puede cambiarse con `NEKOBANK_DB_PATH`, principalmente para tests o entornos
locales alternos.

## Tabla accounts

| Campo | Tipo | Regla |
|---|---|---|
| id | INTEGER | Primary key autoincremental |
| account_number | TEXT | Unico, requerido |
| owner_name | TEXT | Requerido |
| pin_hash | TEXT | PIN hasheado con PBKDF2 |
| balance | INTEGER | Saldo en COP, no negativo |
| failed_attempts | INTEGER | Intentos fallidos, no negativo |
| is_blocked | INTEGER | 0 o 1 |
| daily_withdraw_limit | INTEGER | Limite demo positivo |
| created_at | TEXT | Timestamp SQLite |
| updated_at | TEXT | Actualizado por trigger |

## Tabla transactions

| Campo | Tipo | Regla |
|---|---|---|
| id | INTEGER | Primary key autoincremental |
| account_id | INTEGER | FK a `accounts.id` |
| target_account_id | INTEGER | FK opcional a `accounts.id` |
| type | TEXT | `deposit`, `withdrawal`, `transfer_out`, `transfer_in` |
| amount | INTEGER | Monto positivo |
| previous_balance | INTEGER | Saldo antes del movimiento |
| new_balance | INTEGER | Saldo despues del movimiento |
| description | TEXT | Texto opcional |
| created_at | TEXT | Timestamp SQLite |

## Relaciones

- Una cuenta tiene muchos movimientos.
- Una transferencia genera dos movimientos:
  - `transfer_out` en la cuenta origen.
  - `transfer_in` en la cuenta destino.
- `target_account_id` apunta a la otra cuenta involucrada cuando aplica.

## Reglas de persistencia

- La base no se borra al iniciar el servidor.
- El seed demo crea cuentas solo si no existen.
- El seed no reinicia saldos.
- El seed no elimina historial.
- Las cuentas y movimientos creados durante el uso normal siguen disponibles al
  reiniciar el backend o la PC.

## Consistencia

- Depositos y retiros actualizan saldo y registran movimiento en la misma
  transaccion SQLite.
- Transferencias usan `BEGIN IMMEDIATE` y actualizan ambas cuentas junto con sus
  dos movimientos antes de confirmar.
- Si una validacion falla, se revierte la operacion.

## Seguridad basica

- `pin_hash` nunca guarda el PIN en texto plano.
- Se usa PBKDF2-HMAC-SHA256 con salt aleatoria.
- La app bloquea una cuenta al tercer intento fallido.
- Las sesiones demo se guardan en memoria del backend y no son produccion.
