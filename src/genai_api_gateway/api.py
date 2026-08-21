"""FastAPI surface for the gateway."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .gateway import Gateway, RateLimitExceeded

app = FastAPI(title="GenAI API Gateway")
_gateway = Gateway()


class CompleteRequest(BaseModel):
    prompt: str


class CompleteResponse(BaseModel):
    text: str
    provider: str
    cache_hit: bool
    cost_usd: float
    latency_ms: float


@app.post("/complete", response_model=CompleteResponse)
def complete(request: CompleteRequest) -> CompleteResponse:
    try:
        result = _gateway.complete(request.prompt)
    except RateLimitExceeded as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc
    return CompleteResponse(**asdict(result))


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
