# Step 1: Import ConfigDict for Pydantic model config
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Contract(BaseModel):
    id: Optional[str] = None
    filename: str
    original_filename: str
    upload_date: str = ""
    text_content: str = ""
    page_count: int = 0
    word_count: int = 0
    status: str = "uploaded" #uploaded, analyzed, error

    def model_post_init(self, __context):
        if not self.upload_date:
            self.upload_date = datetime.now().isoformat()
class ClauseAnalysis(BaseModel):
    clause_title: str
    clause_text: str
    explanation: str
    is_standard: bool

class RiskFlag(BaseModel):
    risk_type: str = Field(..., alias="risk_title")
    description: str
    risk_level: RiskLevel
    recommendation: str
    clause_reference: str = ""

    # Allow constructing with either "risk_type" or "risk_title"
    model_config = ConfigDict(populate_by_name=True)

class AnalysisResult(BaseModel):
    id: Optional[str] = None
    contract_id: str
    analysis_date: str = ""
    summary: str = ""
    contract_type: str = ""
    key_clauses: list[ClauseAnalysis] = []
    risk_flags: list[RiskFlag] = []
    overall_risk_level: RiskLevel = RiskLevel.LOW
    recommendations: list[str] = []
    
    def model_post_init(self, __context):
        if not self.analysis_date:
            self.analysis_date = datetime.now().isoformat()

