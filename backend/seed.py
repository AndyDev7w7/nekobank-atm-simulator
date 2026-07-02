from backend.database import SessionLocal
from backend.models import Account
from backend.security import get_password_hash

DEMO_ACCOUNTS = [
    {
        "account_number": "100001",
        "owner_name": "Aiden Dor",
        "pin": "1234",
        "balance": 2500000.0
    },
    {
        "account_number": "100002",
        "owner_name": "Fetuccini Guardian",
        "pin": "2222",
        "balance": 900000.0
    },
    {
        "account_number": "100003",
        "owner_name": "Polar Sentinel",
        "pin": "3333",
        "balance": 1200000.0
    },
    {
        "account_number": "100004",
        "owner_name": "Aiko System",
        "pin": "4444",
        "balance": 5000000.0
    }
]

def seed_data():
    db = SessionLocal()
    try:
        for acc_data in DEMO_ACCOUNTS:
            existing_account = db.query(Account).filter(Account.account_number == acc_data["account_number"]).first()
            if not existing_account:
                new_account = Account(
                    account_number=acc_data["account_number"],
                    owner_name=acc_data["owner_name"],
                    pin_hash=get_password_hash(acc_data["pin"]),
                    balance=acc_data["balance"]
                )
                db.add(new_account)
        db.commit()
    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()
