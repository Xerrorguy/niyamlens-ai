"""Detect contradictory supported constraints on the same subject."""
from itertools import combinations

def detect_conflicts(rules):
    findings=[]
    for a,b in combinations(rules,2):
        x,y=a.constraint,b.constraint
        if x is None or y is None or x.subject!=y.subject:
            continue
        # Never assert a contradiction solely because rule wording is different.
        bounds=[v for v in (x.minimum,y.minimum) if v is not None]
        ceilings=[v for v in (x.maximum,y.maximum) if v is not None]
        clash=(bool(bounds and ceilings) and max(bounds)>min(ceilings))
        clash=clash or bool(x.allowed and y.allowed and x.allowed!=y.allowed)
        if clash:
            findings.append({
                "subject": x.subject,
                "rule_ids": [a.rule_id,b.rule_id],
                "reason": "The extracted unconditional constraints have no common allowed value.",
                "sources": [{"page":r.source_page,"quote":r.evidence} for r in (a,b)]
            })
    return findings
