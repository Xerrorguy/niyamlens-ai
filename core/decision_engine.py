"""Conservative offline scenario assessment for supported, explicit facts."""
import re
from collections import Counter
from core.reliability import ValidationError
from core.rule_extractor import CONDITIONAL

def scenario_facts(scenario):
    text=scenario.casefold()
    numbers={"one":"1","two":"2","three":"3","four":"4","five":"5","six":"6","seven":"7","eight":"8","nine":"9","ten":"10"}
    text=re.sub(r"\b("+"|".join(numbers)+r")\b",lambda m:numbers[m.group()],text)
    facts={}
    candidates={}
    def add(subject,value):
        candidates.setdefault(subject,set()).add(value)
    for sentence in re.split(r"[.!?;\n]+",text):
        if CONDITIONAL.search(sentence) or re.search(r"\b(?:not|might|maybe|could|perhaps|want to|plan to)\b",sentence):
            continue
        if re.search(r"\b(?:participating solo|solo participant|i am solo|i'm solo)\b",sentence):
            add("team size",1)
        for subject,pattern in [
            ("team size",r"\b(?:team (?:of|size is)|team has)\s+(\d+)(?:\s+members)?\b|\b(\d+)\s+members\b"),
            ("page count",r"\b(?:page count is\s+(\d+)|(\d+)\s+pages)\b"),
            ("word count",r"\b(?:word count is\s+(\d+)|(\d+)\s+words)\b"),
            ("attendance percentage",r"\battendance(?: is)?\s+(\d+)\s*(?:%|percent)")
        ]:
            for m in re.finditer(pattern,sentence):
                add(subject,int(next(v for v in m.groups() if v is not None)))
        for m in re.finditer(r"\b(?:using|created|use|have)\s+(?:an?\s+)?(new|old|existing)\s+(?:github\s+)?repository\b",sentence):
            add("repository","new" if m.group(1)=="new" else "old")
        if re.search(r"\b(?:developed|built|started)\s+(?:a\s+)?new project\b|\bproject (?:was )?(?:developed|built|started) during (?:the )?(?:hackathon|event)\b",sentence):
            add("project","new")
        if re.search(r"\b(?:old project|previously developed project|project (?:was )?(?:developed|built|started) (?:before|last month|last year))\b",sentence):
            add("project","old")
    for subject,vals in candidates.items():
        if len(vals)==1: facts[subject]=next(iter(vals))
    return facts

def simulate_decision(scenario,rules):
    if not scenario.strip() or len(scenario)>5000:
        raise ValidationError("Enter a scenario containing 1–5000 characters.")
    if not rules:
        raise ValidationError("Extract rules before evaluating a scenario.")
    facts=scenario_facts(scenario)
    assessments=[]
    for i,rule in enumerate(rules,1):
        c=rule.constraint
        status="Unknown"
        reasoning="This rule cannot be evaluated reliably by the offline engine."
        missing=["Manual review of the original rule."]
        action="Review the cited source."
        if c:
            value=facts.get(c.subject)
            if value is None:
                reasoning=f"No unambiguous supported fact for {c.subject} was found."
                missing=[f"Provide an explicit {c.subject}."]
                action=f"Clarify {c.subject}."
            else:
                ok=(str(value)==c.allowed if c.allowed else isinstance(value,int)
                    and (c.minimum is None or value>=c.minimum)
                    and (c.maximum is None or value<=c.maximum))
                status="Satisfied" if ok else "Violated"
                reasoning=f"Explicit scenario value for {c.subject}: {value}. It {'fits' if ok else 'does not fit'} the extracted constraint."
                missing=[]
                action="Review the source for additional conditions." if ok else "Review and satisfy the cited requirement before proceeding."
        assessments.append(dict(rule_id=f"R-{i:03d}",rule_title=rule.title,category=rule.category,
            status=status,reasoning=reasoning,missing_information=missing,suggested_action=action,
            source_page=rule.source_page,evidence=rule.evidence))
    counts=Counter(a["status"] for a in assessments)
    overall=("Rule Conflict Detected" if counts["Violated"] else
             "More Information Required" if counts["Unknown"] else
             "Assessed Conditions Satisfied")
    return dict(scenario=scenario,overall_status=overall,summary=
                f"Offline checks evaluated {len(assessments)} rule candidates. Unsupported or missing facts remain Unknown.",
                assessments=assessments)
