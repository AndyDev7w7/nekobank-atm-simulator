# Database Schema

## `accounts`
| Field | Type | Description |
|---|---|---|
| id | Integer | PK |
| account_number | String | Unique identifier for login |
| owner_name | String | Name of the owner |
| pin_hash | String | Bcrypt hash of the PIN |
| balance | Float | Current available balance |
| failed_attempts | Integer | Counter for failed logins (max 3) |
| is_blocked | Boolean | True if account is locked |
| daily_withdraw_limit | Float | Limit (default: 1000000.0) |
| created_at | DateTime | Timestamp |
| updated_at | DateTime | Timestamp |

## `transactions`
| Field | Type | Description |
|---|---|---|
| id | Integer | PK |
| account_id | Integer | FK to accounts (owner of this tx record) |
| target_account_id | Integer | FK to accounts (optional, for transfers) |
| type | String | deposit, withdrawal, transfer_out, transfer_in |
| amount | Float | Amount of the transaction |
| previous_balance | Float | Balance before tx |
| new_balance | Float | Balance after tx |
| description | String | Short description |
| created_at | DateTime | Timestamp |
