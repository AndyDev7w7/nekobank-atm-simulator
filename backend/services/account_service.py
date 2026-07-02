from sqlalchemy.orm import Session
from backend.models import Account
from backend.security import verify_password

def get_account_by_number(db: Session, account_number: str) -> Account:
    return db.query(Account).filter(Account.account_number == account_number).first()

def get_account_by_id(db: Session, account_id: int) -> Account:
    return db.query(Account).filter(Account.id == account_id).first()

def authenticate_account(db: Session, account_number: str, pin: str) -> Account:
    account = get_account_by_number(db, account_number)
    if not account:
        return None
    
    if account.is_blocked:
        return account # Still return account so caller can check if blocked

    if not verify_password(pin, account.pin_hash):
        account.failed_attempts += 1
        if account.failed_attempts >= 3:
            account.is_blocked = True
        db.commit()
        return None

    # Reset failed attempts on success
    if account.failed_attempts > 0:
        account.failed_attempts = 0
        db.commit()

    return account
