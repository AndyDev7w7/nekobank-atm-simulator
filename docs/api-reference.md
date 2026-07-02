# API Reference

## Auth

### `POST /api/auth/login`
- **Body:** `{"account_number": "100001", "pin": "1234"}`
- **Response:** `{"message": "Login successful", "token": "token_100001"}`
- **Errors:** 401 (Invalid credentials), 403 (Account blocked)

## Banking

### `GET /api/me`
- **Headers:** `Authorization: Bearer token_...`
- **Response:** `{"account_number": "...", "owner_name": "...", "balance": 100, "is_blocked": false}`

### `GET /api/balance`
- **Headers:** `Authorization: Bearer token_...`
- **Response:** `{"balance": 100}`

## Transactions

### `POST /api/deposit`
- **Headers:** `Authorization: Bearer token_...`
- **Body:** `{"amount": 50000}`
- **Response:** Transaction Object
- **Errors:** 400 (Amount must be > 0)

### `POST /api/withdraw`
- **Headers:** `Authorization: Bearer token_...`
- **Body:** `{"amount": 50000}`
- **Response:** Transaction Object
- **Errors:** 400 (Insufficient funds, amount > 0)

### `POST /api/transfer`
- **Headers:** `Authorization: Bearer token_...`
- **Body:** `{"amount": 50000, "target_account_number": "100002"}`
- **Response:** Transaction Object
- **Errors:** 400 (Insufficient funds), 404 (Target account not found)

### `GET /api/transactions`
- **Headers:** `Authorization: Bearer token_...`
- **Response:** Array of Transaction Objects

### `GET /api/receipt/{transaction_id}`
- **Headers:** `Authorization: Bearer token_...`
- **Response:** Receipt Object
