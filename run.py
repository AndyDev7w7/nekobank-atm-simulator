import uvicorn
import os
import sys

# Ensure backend can be imported
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.database import engine, Base
from backend.seed import seed_data

def init_db():
    print("Initialize database...")
    Base.metadata.create_all(bind=engine)
    print("Database initialized.")
    print("Running seed data...")
    seed_data()
    print("Seed data finished.")

if __name__ == "__main__":
    init_db()
    print("=" * 50)
    print("NekoBank ATM Simulator is starting...")
    print("Access the frontend at: http://127.0.0.1:8000")
    print("=" * 50)
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
