import os

import uuid

from fastapi import APIRouter, UploadFile, File, HTTPException
from app.config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB, UPLOAD_DIR

from app.services.document_parser import text_extraction
from app.models import Contract
from app.database import contracts_collection

router = APIRouter(
    prefix="/contracts",
    tags=["contracts"]
)

@router.post("/upload")
async def upload_contract(file: UploadFile = File(...)):
    """Upload a contract for analysis."""
    try:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"File type {ext} is not allowed. Allowed types: {ALLOWED_EXTENSIONS}")

        content = await file.read()
        size_file = len(content) / 1024 / 1024  # Convert bytes to megabytes
        if size_file > MAX_FILE_SIZE_MB:
            raise HTTPException(status_code=400, detail=f"File size exceeds the limit of {MAX_FILE_SIZE_MB} MB.")

        os.makedirs(UPLOAD_DIR, exist_ok=True)
        unique_name = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(UPLOAD_DIR, unique_name)
        with open(file_path, "wb") as f:
            f.write(content)

        parsed_text = text_extraction(file_path)

        contract_data = Contract(
            filename=unique_name,
            original_filename=file.filename,
            text_content=parsed_text["text"] if isinstance(parsed_text, dict) else parsed_text,
            page_count=parsed_text.get("page_count", 0) if isinstance(parsed_text, dict) else len(parsed_text.splitlines()),
            word_count=parsed_text.get("word_count", 0) if isinstance(parsed_text, dict) else len(parsed_text.split())
        )

        doc = contract_data.model_dump()
        result = contracts_collection.insert_one(doc)

        contract_id = str(result.inserted_id)
        contract_data.id = contract_id

        return {
            "message": "File uploaded and processed successfully.", 
            "contract": contract_data.model_dump(),
            "id": contract_data.id
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/")
async def list_contracts():
    """Retrieve a list of uploaded contracts."""
    try:
        contracts = []
        for doc in contracts_collection.find({}, {"text_content": 0}):  # Exclude text_content for listing
            contract = Contract(**doc)
            contract.id = str(doc["_id"])
            contracts.append(contract.model_dump())
        return {"contracts": contracts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve contracts: {str(e)}")

@router.get("/{contract_id}")
async def get_contract(contract_id: str):
    """Retrieve details of a specific contract."""
    from bson import ObjectId
    try:
        doc = contracts_collection.find_one({"_id": ObjectId(contract_id)})
        if not doc:
            raise HTTPException(status_code=404, detail="Contract not found.")
        contract = Contract(**doc)
        contract.id = str(doc["_id"])
        return {"contract": contract.model_dump()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve contract: {str(e)}")