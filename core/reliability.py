"""Safe failure messages. Do not expose credentials, raw service responses or paths."""
class ValidationError(ValueError):
    pass

def friendly_error(error):
    if isinstance(error, ValidationError):
        return str(error)
    status = getattr(error, "status_code", None)
    if isinstance(error, TimeoutError):
        return "The operation timed out. Please retry."
    if status == 429:
        return "The service is busy or has reached its limit. Use the offline demo."
    if isinstance(status, int) and status >= 500:
        return "The service is temporarily unavailable. Use the offline demo."
    if isinstance(error, ConnectionError):
        return "A connection failed. The offline demo remains available."
    return "The operation could not be completed. Check the input and try again."

def normalize(text):
    return " ".join(str(text or "").split())

def evidence_matches(rule, pages):
    return any(
        p["page"] == rule.source_page and
        bool(normalize(rule.evidence)) and
        normalize(rule.evidence) in normalize(p["text"])
        for p in pages
    )
