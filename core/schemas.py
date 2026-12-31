
from pydantic import BaseModel
from typing import Literal


class Rule(BaseModel):
    rule_id: str
    title: str

    category: Literal[
        "Eligibility",
        "Requirement",
        "Restriction",
        "Deadline",
        "Exception",
        "Other"
    ]

    description: str
    condition: str
    consequence: str
    exceptions: list[str]
    source_page: int
    evidence: str


class DocumentAnalysis(BaseModel):
    document_title: str
    summary: str
    rules: list[Rule]
