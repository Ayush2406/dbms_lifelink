from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from database import get_connection
from routers import donors, patients, centers, inventory, matches, records


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("=" * 60)
    print("🩸 LifeLink — Donor & Resource Locator")
    print("=" * 60)
    conn = get_connection()
    if conn:
        print("✓ MySQL connection OK")
        conn.close()
    else:
        print("✗ MySQL connection FAILED — check database.py")
    print("✓ Docs: http://localhost:8000/api/docs")
    print("=" * 60)
    yield
    print("🩸 LifeLink shutting down.")


app = FastAPI(
    title="LifeLink API",
    description="Emergency Donor & Resource Locator — raw SQL, no ORM",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static files (CSS, JS) ────────────────────────────────────────────────────
static_dir = Path(__file__).parent / "frontend" / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# ── API Routers ───────────────────────────────────────────────────────────────
app.include_router(donors.router)
app.include_router(patients.router)
app.include_router(centers.router)
app.include_router(inventory.router)
app.include_router(matches.router)
app.include_router(records.router)

# ── Frontend page routes ──────────────────────────────────────────────────────
FRONTEND = Path(__file__).parent / "frontend"


def _page(filename: str):
    f = FRONTEND / filename
    return FileResponse(str(f), media_type="text/html") if f.exists() \
        else {"error": f"{filename} not found"}


@app.get("/")
@app.get("/index.html")
async def page_index():
    return _page("index.html")


@app.get("/donor_register.html")
async def page_donor_register():
    return _page("donor_register.html")


@app.get("/patient_search.html")
async def page_patient_search():
    return _page("patient_search.html")


@app.get("/centers.html")
async def page_centers():
    return _page("centers.html")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)