
from typing import Literal
from pydantic import BaseModel


class RuleAssessment(BaseModel):

    rule_id: str

    status: Literal[
        "Satisfied",
        "Violated",
        "Unknown",
        "Not Applicable"
    ]

    reasoning: str
    missing_information: list[str]
    suggested_action: str


class DecisionAnalysis(BaseModel):

    summary: str
    assessments: list[RuleAssessment]
