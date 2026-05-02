from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from pathlib import Path
from contextlib import asynccontextmanager

# Import database first (before routers, to avoid circular imports)
from database import get_connection

# Import routers
from routers import donors, patients, centers, inventory, matches, records

# ────────────────────────────────────────────────────────────────────
# FastAPI Application Setup
# ────────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize application on startup and clean up on shutdown"""
    print("=" * 60)
    print("🩸 LifeLink API Starting...")
    print("=" * 60)
    
    # Test database connection
    conn = get_connection()
    if conn:
        print("✓ Database connection successful")
        conn.close()
    else:
        print("✗ Database connection failed")
    
    print("✓ API ready at http://localhost:8000")
    print("✓ API Documentation at http://localhost:8000/api/docs")
    print("=" * 60)
    
    yield
    
    print("\n" + "=" * 60)
    print("🩸 LifeLink API Shutting down...")
    print("=" * 60)

app = FastAPI(
    title="LifeLink API",
    description="Emergency Donor Locator - Blood & Bone Marrow Donation System",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    redoc_url="/api/redoc",
    lifespan=lifespan
)

# ────────────────────────────────────────────────────────────────────
# CORS Middleware - Enable frontend to access API
# ────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ────────────────────────────────────────────────────────────────────
# Static Files & Frontend
# ────────────────────────────────────────────────────────────────────

# Serve static files (CSS, JS)
static_path = Path(__file__).parent / "frontend" / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# ────────────────────────────────────────────────────────────────────
# Include All Routers
# ────────────────────────────────────────────────────────────────────

app.include_router(donors.router)
app.include_router(patients.router)
app.include_router(centers.router)
app.include_router(inventory.router)
app.include_router(matches.router)
app.include_router(records.router)

# ────────────────────────────────────────────────────────────────────
# Health Check Endpoints
# ────────────────────────────────────────────────────────────────────

@app.get("/api")
def root():
    """Root endpoint - Returns welcome message"""
    return {
        "message": "Welcome to LifeLink API",
        "description": "Emergency Donor Locator - Blood & Bone Marrow Donation System",
        "version": "1.0.0",
        "docs": "/api/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    conn = get_connection()
    if conn:
        conn.close()
        return {
            "status": "healthy",
            "database": "connected"
        }
    else:
        raise HTTPException(status_code=503, detail="Database connection failed")


# ────────────────────────────────────────────────────────────────────
# Frontend Routes
# ────────────────────────────────────────────────────────────────────

frontend_path = Path(__file__).parent / "frontend"

@app.get("/index.html")
@app.get("/")
async def serve_index():
    """Serve the main HTML page"""
    index_file = frontend_path / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file), media_type="text/html")
    return {"error": "Frontend not found"}


@app.get("/donor_register.html")
async def serve_donor_register():
    """Serve donor registration page"""
    file = frontend_path / "donor_register.html"
    if file.exists():
        return FileResponse(str(file), media_type="text/html")
    return {"error": "Page not found"}


@app.get("/patient_search.html")
async def serve_patient_search():
    """Serve patient search page"""
    file = frontend_path / "patient_search.html"
    if file.exists():
        return FileResponse(str(file), media_type="text/html")
    return {"error": "Page not found"}


@app.get("/centers.html")
async def serve_centers():
    """Serve donation centers page"""
    file = frontend_path / "centers.html"
    if file.exists():
        return FileResponse(str(file), media_type="text/html")
    return {"error": "Page not found"}





# ────────────────────────────────────────────────────────────────────
# Error Handlers
# ────────────────────────────────────────────────────────────────────

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return {
        "error": exc.detail,
        "status_code": exc.status_code
    }


# ────────────────────────────────────────────────────────────────────
# API Documentation
# ────────────────────────────────────────────────────────────────────

@app.get("/api/info")
def api_info():
    """Get complete API information and endpoints"""
    return {
        "application": "LifeLink - Emergency Donor Locator",
        "version": "1.0.0",
        "endpoints": {
            "donors": {
                "GET /donors/": "Get all donors",
                "GET /donors/{donor_id}": "Get donor by ID",
                "GET /donors/search/blood": "Search blood donors by blood group and city",
                "GET /donors/search/marrow": "Search marrow donors by HLA type and city",
                "GET /donors/search/resource": "Search donors by resource type and city",
                "GET /donors/stats/leaderboard": "Get donor leaderboard",
                "POST /donors/": "Register new donor"
            },
            "patients": {
                "GET /patients/": "Get all patients",
                "GET /patients/{patient_id}": "Get patient by ID",
                "GET /patients/filter/critical": "Get critical patients",
                "GET /patients/filter/city": "Filter patients by city",
                "GET /patients/filter/resource": "Filter patients by required resource",
                "POST /patients/": "Register new patient"
            },
            "centers": {
                "GET /centers/": "Get all donation centers",
                "GET /centers/{center_id}": "Get center by ID",
                "POST /centers/": "Register new center"
            },
            "inventory": {
                "GET /inventory/": "Get all inventory",
                "GET /inventory/by-resource": "Get inventory by resource type",
                "POST /inventory/": "Add new inventory"
            },
            "matches": {
                "GET /matches/": "Get all matches",
                "GET /matches/patient/{patient_id}": "Find matches for patient",
                "POST /matches/": "Create new match"
            },
            "records": {
                "GET /records/": "Get all records",
                "GET /records/donation": "Get donation records",
                "POST /records/": "Create new record"
            }
        }
    }


# ────────────────────────────────────────────────────────────────────
# Run Instructions (for reference)
# ────────────────────────────────────────────────────────────────────
# To run this application:
# 1. Install dependencies: pip install -r requirements.txt
# 2. Start the server: uvicorn main:app --reload
# 3. Access API documentation: http://localhost:8000/api/docs
# ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)