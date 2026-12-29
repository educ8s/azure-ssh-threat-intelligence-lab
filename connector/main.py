"""REST API that exposes attack data from the honeypot."""
import logging

import requests
from fastapi import FastAPI, HTTPException, Query

import log_analytics

logger = logging.getLogger("uvicorn.error")
app = FastAPI(title="Honeypot Connector")


def fetch(query, *args):
    """Run a Log Analytics query, turning any failure into a 502."""
    try:
        return query(*args)
    except (requests.RequestException, RuntimeError) as error:
        # Details go to our log; the caller only gets a generic message.
        logger.error("Log Analytics request failed: %s", error)
        raise HTTPException(status_code=502, detail="Could not read from Log Analytics")


@app.get("/health")
def health():
    # Doesn't call Azure: an Azure outage shouldn't make Kubernetes restart us.
    return {"status": "ok"}


@app.get("/top-attackers")
def top_attackers(
    days: int = Query(30, ge=1, le=90),
    limit: int = Query(10, ge=1, le=100),
):
    return fetch(log_analytics.top_attackers, days, limit)


@app.get("/overview")
def overview(days: int = Query(7, ge=1, le=90)):
    return fetch(log_analytics.overview, days)


@app.get("/top-countries")
def top_countries(
    days: int = Query(7, ge=1, le=90),
    limit: int = Query(10, ge=1, le=100),
):
    return fetch(log_analytics.top_countries, days, limit)


@app.get("/top-passwords")
def top_passwords(
    days: int = Query(7, ge=1, le=90),
    limit: int = Query(10, ge=1, le=100),
):
    return fetch(log_analytics.top_passwords, days, limit)


@app.get("/dashboard")
def dashboard(days: int = Query(7, ge=1, le=90)):
    """Everything the e-paper dashboard needs, in one request."""
    return {
        "days": days,
        "overview": fetch(log_analytics.overview, days),
        "countries": fetch(log_analytics.top_countries, days, 50),
        "passwords": fetch(log_analytics.top_passwords, days, 5),
    }
