"""Entrypoint: run the FastAPI app with uvicorn (`python -m genai_api_gateway`)."""

from __future__ import annotations

import uvicorn


def main() -> int:
    uvicorn.run("genai_api_gateway.api:app", host="0.0.0.0", port=8001)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
