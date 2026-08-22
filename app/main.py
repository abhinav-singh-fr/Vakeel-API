from fastapi import FastAPI
from app.database import init_db

app = FastAPI(
    title="Vakeel Vision API",
    description="Vakeel Vision is powerful API for contract analysis using Gemini",
    version="1.0.0",
)

@app.on_event("startup")
def startup_event():
    init_db()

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