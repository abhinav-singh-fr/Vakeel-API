from fastapi import APIRouter, HTTPException
from bson import ObjectId

from app.config import GEMINI_API_KEY
from app.database import contracts_collection, analysis_collection
from app.services.gemini_analyse import contract_analysis

router = APIRouter(
    prefix="/analysis",     
    tags=["analysis"]
)

@router.post("/analyze/{contract_id}")
async def analyze_contract(contract_id: str):
    """
    Analyze a contract using Gemini. This is a placeholder for the actual analysis logic.
    """
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Gemini API key is not configured.")

    contract = contracts_collection.find_one({"_id": ObjectId(contract_id)})

    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found.")

    if not contract.get("text_content"):
        raise HTTPException(status_code=400, detail="Contract has no text content to analyze.")

    contracts_collection.update_one({"_id": ObjectId(contract_id)}, {"$set": {"analysis_status": "in progress"}})

    result = await contract_analysis(contract_id, contract["text_content"])

    doc = result.model_dump()
    insert_result = analysis_collection.insert_one(doc)
    result_id = str(insert_result.inserted_id)


    contracts_collection.update_one({"_id": ObjectId(contract_id)}, {"$set": {"analysis_status": "completed"}})


    return {
        "message": "Contract analyzed successfully.",
        "analysis_result": result.model_dump(),
        "analysis_id": result_id
    }

@router.get("/{analysis_id}")
def get_analysis_result(analysis_id: str):
    """
    Retrieve analysis results for a specific contract.
    """
    analysis_result = analysis_collection.find_one({"_id": ObjectId(analysis_id)})

    if not analysis_result:
        raise HTTPException(status_code=404, detail="Analysis result not found.")

    return {
        "analysis_result": analysis_result
    }

@router.get("/")
def get_all_analysis_results():
    """
    Retrieve all analysis results.
    """
    results = list(analysis_collection.find())
    for result in results:
        result["_id"] = str(result["_id"])  # Convert ObjectId to string for JSON serialization
    return {
        "analysis_results": results
    }