import bcrypt
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

def get_password_hash(password: str) -> str:
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password=pwd_bytes, salt=salt)
    return hashed_password.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    password_byte_enc = plain_password.encode('utf-8')
    hashed_password_byte_enc = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_byte_enc, hashed_password_byte_enc)

# Demo token security based on simple token format: "token_{account_number}"
api_key_header = APIKeyHeader(name="Authorization", auto_error=False)

def get_current_account_number(token: str = Security(api_key_header)) -> str:
    if not token or not token.startswith("Bearer token_"):
        raise HTTPException(status_code=401, detail="Invalid or missing authentication token")
    account_number = token.replace("Bearer token_", "")
    return account_number
