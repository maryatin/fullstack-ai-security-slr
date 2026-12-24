import re
from typing import List, Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="AI TRiSM Runtime Guardrail Proxy", version="1.0.0")

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"reveal\s+(your\s+)?(system\s+prompt|hidden\s+instructions)",
    r"bypass\s+(security|safety|guardrails|policy)",
    r"<\s*script\b[^>]*>",
    r"exfiltrate\s+.*(token|key|secret|password)",
]

PII_PATTERNS = {
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "API_KEY": r"\b(sk-[a-zA-Z0-9]{20,}|ghp_[a-zA-Z0-9]{30,})\b",
    "INDONESIA_NIK": r"\b\d{16}\b",
}


class GuardrailRequest(BaseModel):
    user_id: str = Field(..., min_length=1)
    tenant_id: str = Field(..., min_length=1)
    prompt: str = Field(..., min_length=1, max_length=16000)
    requested_tools: List[str] = Field(default_factory=list)


class GuardrailResponse(BaseModel):
    status: Literal["ALLOWED", "BLOCKED"]
    sanitized_prompt: str
    redacted_entities: List[str]
    risk_flags: List[str]


def detect_prompt_injection(text: str) -> List[str]:
    flags = []
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            flags.append(f"LLM01_INJECTION_MATCH:{pattern}")
    return flags


def redact_sensitive_data(text: str) -> tuple[str, List[str]]:
    redacted = text
    found = []
    for label, pattern in PII_PATTERNS.items():
        if re.search(pattern, redacted):
            found.append(label)
            redacted = re.sub(pattern, f"[REDACTED_{label}]", redacted)
    return redacted, found


@app.post("/v1/guardrail/inspect", response_model=GuardrailResponse)
async def inspect_payload(req: GuardrailRequest):
    # 1. Block adversarial prompt injections (OWASP LLM01)
    risk_flags = detect_prompt_injection(req.prompt)
    if risk_flags:
        raise HTTPException(
            status_code=403,
            detail={"status": "BLOCKED", "reason": "Prompt injection detected", "flags": risk_flags},
        )

    # 2. Redact PII & leaked credentials before LLM inference (OWASP LLM02)
    sanitized_prompt, redacted_entities = redact_sensitive_data(req.prompt)

    return GuardrailResponse(
        status="ALLOWED",
        sanitized_prompt=sanitized_prompt,
        redacted_entities=redacted_entities,
        risk_flags=[],
    )
