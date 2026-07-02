# API Reference - NekoBank ATM

Base URL local:

```txt
http://127.0.0.1:8000
```

Los endpoints protegidos usan:

```txt
Authorization: Bearer <token>
```

## GET /api/health

Verifica estado de la app.

Respuesta `200`:

```json
{
  "status": "ok",
  "app": "NekoBank ATM Simulator",
  "database": "sqlite",
  "database_path": ".../backend/data/nekobank.db",
  "external_services": false
}
```

## POST /api/auth/login

Inicia sesion demo.

Body:

```json
{
  "account_number": "100001",
  "pin": "1234"
}
```

Respuesta `200`:

```json
{
  "message": "Bienvenido a NekoBank.",
  "token": "demo-token",
  "token_type": "bearer",
  "account": {
    "account_number": "100001",
    "owner_name": "Aiden Dor",
    "balance": 2500000,
    "is_blocked": false
  }
}
```

Errores:

- `401`: numero de cuenta o PIN incorrecto.
- `423`: cuenta bloqueada por seguridad.
- `422`: body incompleto o invalido.

## POST /api/auth/logout

Cierra la sesion demo actual.

Headers: `Authorization: Bearer <token>`

Respuesta `200`:

```json
{
  "message": "Sesion cerrada para Aiden Dor."
}
```

Errores:

- `401`: sesion ausente, expirada o invalida.

## GET /api/me

Devuelve la cuenta autenticada.

Respuesta `200`:

```json
{
  "account": {
    "id": 1,
    "account_number": "100001",
    "owner_name": "Aiden Dor",
    "balance": 2500000,
    "failed_attempts": 0,
    "is_blocked": false,
    "daily_withdraw_limit": 2000000,
    "created_at": "2026-07-02 06:00:00",
    "updated_at": "2026-07-02 06:00:00"
  }
}
```

Errores:

- `401`: sesion requerida o invalida.
- `423`: cuenta bloqueada.

## GET /api/balance

Consulta saldo actual.

Respuesta `200`:

```json
{
  "account_number": "100001",
  "balance": 2500000,
  "currency": "COP"
}
```

Errores:

- `401`: sesion requerida o invalida.
- `423`: cuenta bloqueada.

## POST /api/deposit

Deposita dinero en la cuenta autenticada.

Body:

```json
{
  "amount": 100000,
  "description": "Deposito de prueba"
}
```

Respuesta `200`:

```json
{
  "message": "Deposito completado. Polar esta vigilando.",
  "account": {
    "account_number": "100001",
    "balance": 2600000
  },
  "receipt": {
    "transaction_id": 1,
    "type": "deposit",
    "source_account": "100001",
    "destination_account": null,
    "amount": 100000,
    "previous_balance": 2500000,
    "new_balance": 2600000,
    "created_at": "2026-07-02 06:00:00",
    "message": "Deposito completado correctamente."
  }
}
```

Errores:

- `400`: monto cero, negativo o no entero.
- `401`: sesion requerida o invalida.
- `423`: cuenta bloqueada.

## POST /api/withdraw

Retira dinero de la cuenta autenticada.

Body:

```json
{
  "amount": 50000,
  "description": "Retiro ATM"
}
```

Respuesta `200`: igual estructura que deposito, con `type: "withdrawal"`.

Errores:

- `400`: monto invalido o fondos insuficientes.
- `401`: sesion requerida o invalida.
- `423`: cuenta bloqueada.

## POST /api/transfer

Transfiere dinero a otra cuenta existente.

Body:

```json
{
  "target_account_number": "100002",
  "amount": 75000,
  "description": "Transferencia demo"
}
```

Respuesta `200`:

```json
{
  "message": "Transferencia completada. Polar esta vigilando.",
  "account": {
    "account_number": "100001",
    "balance": 2425000
  },
  "receipt": {
    "transaction_id": 3,
    "type": "transfer_out",
    "source_account": "100001",
    "destination_account": "100002",
    "amount": 75000,
    "previous_balance": 2500000,
    "new_balance": 2425000
  }
}
```

Errores:

- `400`: monto invalido, fondos insuficientes o transferencia a la misma cuenta.
- `401`: sesion requerida o invalida.
- `404`: cuenta destino inexistente.
- `423`: cuenta origen o destino bloqueada.

## GET /api/transactions

Lista movimientos de la cuenta autenticada.

Query opcional:

```txt
limit=50
```

Respuesta `200`:

```json
{
  "transactions": [
    {
      "id": 1,
      "account_id": 1,
      "target_account_id": null,
      "type": "deposit",
      "amount": 100000,
      "previous_balance": 2500000,
      "new_balance": 2600000,
      "description": "Deposito de prueba",
      "created_at": "2026-07-02 06:00:00"
    }
  ]
}
```

Errores:

- `401`: sesion requerida o invalida.
- `423`: cuenta bloqueada.

## GET /api/receipt/{transaction_id}

Devuelve un recibo de una transaccion propia.

Respuesta `200`:

```json
{
  "receipt": {
    "transaction_id": 1,
    "type": "deposit",
    "source_account": "100001",
    "destination_account": null,
    "amount": 100000,
    "previous_balance": 2500000,
    "new_balance": 2600000,
    "description": "Deposito de prueba",
    "created_at": "2026-07-02 06:00:00",
    "message": "Deposito completado correctamente."
  }
}
```

Errores:

- `401`: sesion requerida o invalida.
- `404`: recibo no encontrado o no pertenece a la cuenta autenticada.
- `423`: cuenta bloqueada.
