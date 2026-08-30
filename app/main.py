from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import init_db
from app.routes.contracts import router as contracts_router
from app.routes.analysis import router as analysis_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        init_db()
    except Exception as e:
        print(f"Warning: Failed to initialize database on startup: {e}")
    yield
    # Shutdown

app = FastAPI(
    title="Vakeel Vision API",
    description="Vakeel Vision is powerful API for contract analysis using Gemini",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(contracts_router)
app.include_router(analysis_router)

@app.get("/")
async def root():
    return {
        "app": "Vakeel Vision API",
        "version": "1.0.0",
        "endpoints": {
            "POST /contracts/upload": "Upload a contract for analysis",
            "GET /contracts": "Retrieve a list of uploaded contracts",
            "GET /contracts/{id}": "Retrieve details of a specific contract",
            "POST /analysis/analyze/{contract_id}": "Analyze a contract using Gemini",
            "GET /analysis/{analysis_id}": "Retrieve analysis results for a specific contract",
            "GET /analysis/contract/{contract_id}": "Retrieve all analysis results for a specific contract",
        }
    }
