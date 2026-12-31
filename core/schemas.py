from typing import Literal
from pydantic import BaseModel, Field

class Constraint(BaseModel):
    subject: str
    minimum: int | None = None
    maximum: int | None = None
    allowed: str | None = None

class Rule(BaseModel):
    rule_id: str
    title: str
    category: Literal["Eligibility","Requirement","Restriction","Deadline","Exception","Other"]
    description: str
    condition: str = "Not specified"
    consequence: str = "Not specified"
    exceptions: list[str] = Field(default_factory=list)
    source_page: int
    evidence: str
    constraint: Constraint | None = None

class DocumentAnalysis(BaseModel):
    document_title: str
    summary: str
    rules: list[Rule]
