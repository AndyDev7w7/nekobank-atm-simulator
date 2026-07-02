from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from backend.database import get_db_path, init_db
from backend.routes import auth, banking, transactions
from backend.seed import seed_demo_accounts


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = PROJECT_ROOT / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_demo_accounts()
    yield


app = FastAPI(
    title="NekoBank ATM Simulator",
    version="1.0.0",
    description="Simulador local de cajero y banca digital con FastAPI, SQLite y frontend vanilla.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth.router)
app.include_router(banking.router)
app.include_router(transactions.router)

app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "app": "NekoBank ATM Simulator",
        "database": "sqlite",
        "database_path": str(get_db_path()),
        "external_services": False,
    }


@app.get("/")
def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> Response:
    return Response(status_code=204)
