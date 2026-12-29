"""REST API that exposes attack data from the honeypot."""
import logging

import requests
from fastapi import FastAPI, HTTPException, Query

import log_analytics

logger = logging.getLogger("uvicorn.error")
app = FastAPI(title="Honeypot Connector")


@app.get("/health")
def health():
    # Doesn't call Azure: an Azure outage shouldn't make Kubernetes restart us.
    return {"status": "ok"}


@app.get("/top-attackers")
def top_attackers(
    days: int = Query(30, ge=1, le=90),
    limit: int = Query(10, ge=1, le=100),
):
    try:
        return log_analytics.top_attackers(days, limit)
    except (requests.RequestException, RuntimeError) as error:
        # Details go to our log; the caller only gets a generic message.
        logger.error("Log Analytics request failed: %s", error)
        raise HTTPException(status_code=502, detail="Could not read from Log Analytics")
