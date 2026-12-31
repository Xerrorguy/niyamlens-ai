"""Offline, conservative rule extraction for explicit policy sentences."""
import re
from core.schemas import Constraint, Rule, DocumentAnalysis
from core.reliability import ValidationError, normalize, evidence_matches

SUBJECTS = {
    "team size": r"(?:team size|teams?|members per team)",
    "page count": r"(?:page count|number of pages|pages?)",
    "word count": r"(?:word count|number of words|words?)",
    "attendance percentage": r"(?:attendance|attendance percentage)",
}
CONDITIONAL = re.compile(r"\b(?:if|unless|except|exception|provided that|only when|for students|for applicants|for teams|may be waived|either|or|some|certain)\b", re.I)
RULE_CUE = re.compile(r"\b(?:must|shall|required|mandatory|prohibited|not allowed|permitted|allowed|deadline|submissions? (?:open|close)|hackathon ends|at least|at most|minimum|maximum|no fewer|no more)\b", re.I)

def parse_constraint(text):
    t = text.casefold()
    if CONDITIONAL.search(t):
        return None
    # Only model explicit unconditional statements.
    if re.search(r"\b(?:new github repositor(?:y|ies) (?:is|are) required|must create a new github repository|must use a new (?:github )?repository|old (?:github )?repositories are (?:prohibited|not allowed))\b",t):
        return Constraint(subject="repository", allowed="new")
    if re.search(r"\b(?:past projects|previously developed projects|old projects) (?:are|is) (?:prohibited|not allowed)\b|\b(?:must develop a new project|must be developed during the hackathon)\b",t):
        return Constraint(subject="project", allowed="new")

    subjects = [s for s, pattern in SUBJECTS.items() if re.search(r"\b"+pattern+r"\b",t)]
    if len(subjects) != 1:
        return None
    subject=subjects[0]
    # Recognize explicit bounds, not arbitrary numbers in a sentence.
    lower=upper=None
    match=re.search(r"\b(?:between\s+)?(\d+)\s*(?:to|and|[-–])\s*(\d+)\b", t)
    if match and ("between" in t or re.search(r"\b(?:must|shall|required)\b",t)):
        lower,upper=map(int,match.groups())
    low=re.search(r"\b(?:at least|minimum(?: of)?|no fewer than)\s+(\d+)",t)
    high=re.search(r"\b(?:at most|maximum(?: of)?|no more than)\s+(\d+)",t)
    exact=re.search(r"\bexactly\s+(\d+)",t)
    if low: lower=int(low.group(1))
    if high: upper=int(high.group(1))
    if exact: lower=upper=int(exact.group(1))
    if lower is None and upper is None:
        return None
    # Avoid extracting a constraint from a negative comparison or ambiguous units.
    if re.search(r"\b(?:not at least|not at most|not exactly)\b",t):
        return None
    if subject=="attendance percentage" and ("%" not in t and "percent" not in t):
        return None
    return Constraint(subject=subject,minimum=lower,maximum=upper)

def categorize(text, constraint):
    t=text.casefold()
    if re.search(r"\b(?:unless|except|exception)\b",t): return "Exception"
    if re.search(r"\b(?:prohibited|not allowed|forbidden)\b",t): return "Restriction"
    if re.search(r"\b(?:deadline|submissions? (?:open|close)|hackathon ends)\b",t): return "Deadline"
    if constraint and constraint.subject in {"team size","attendance percentage"}: return "Eligibility"
    if "eligible" in t or "participation is allowed" in t: return "Eligibility"
    return "Requirement"

def extract_rules(pages, document_title="Uploaded document"):
    if not pages or not any(normalize(p.get("text")) for p in pages):
        raise ValidationError("No readable text found. Use a text-based PDF.")
    if len(pages)>100 or sum(len(p.get("text","")) for p in pages)>200_000:
        raise ValidationError("Use a shorter document: at most 100 pages and 200,000 characters.")
    rules=[]
    for page in pages:
        # Preserve real source text, allowing only whitespace normalization.
        lines=normalize(page.get("text"))
        for clause in re.split(r"(?<=[.!?;])\s+", lines):
            clause=clause.strip()
            if not RULE_CUE.search(clause):
                continue
            constraint=parse_constraint(clause)
            category=categorize(clause,constraint)
            rule=Rule(rule_id=f"R-{len(rules)+1:03d}",
                      title=(constraint.subject.title() if constraint else clause[:68]+("…" if len(clause)>68 else "")),
                      category=category,description=clause,
                      condition="Explicit supported constraint" if constraint else "Manual interpretation required",
                      source_page=page["page"], evidence=clause,
                      constraint=constraint,
                      exceptions=[clause] if category=="Exception" else [])
            if evidence_matches(rule,pages):
                rules.append(rule)
    return DocumentAnalysis(document_title=document_title,
                            summary=f"Offline extraction identified {len(rules)} explicit rule candidates. Complex conditions, deadlines and exceptions may require manual review.",
                            rules=rules)
