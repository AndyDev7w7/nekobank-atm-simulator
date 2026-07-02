from __future__ import annotations

import os
from pathlib import Path

import uvicorn

from backend.database import get_db_path, init_db
from backend.seed import seed_demo_accounts


HOST = "127.0.0.1"
PORT = int(os.getenv("PORT", "8000"))


def main() -> None:
    init_db()
    seed_demo_accounts()

    db_path = get_db_path()
    frontend_url = f"http://{HOST}:{PORT}"

    print("NekoBank ATM Simulator")
    print(f"SQLite database: {db_path}")
    print(f"Open the app:    {frontend_url}")
    print("Press CTRL+C to stop the server.")

    uvicorn.run("backend.main:app", host=HOST, port=PORT, reload=False)


if __name__ == "__main__":
    main()
