"""Read-only access to the honeypot logs in Azure Log Analytics."""
import os

import msal
import requests
from dotenv import load_dotenv

load_dotenv()

SCOPE = "https://api.loganalytics.io/.default"
API = "https://api.loganalytics.io/v1/workspaces"

# Created once and reused, so MSAL can cache the token between calls.
_app = msal.ConfidentialClientApplication(
    client_id=os.environ["AZURE_CLIENT_ID"],
    authority=f"https://login.microsoftonline.com/{os.environ['AZURE_TENANT_ID']}",
    client_credential=os.environ["AZURE_CLIENT_SECRET"],
)


def get_token() -> str:
    result = _app.acquire_token_for_client(scopes=[SCOPE])
    if "access_token" not in result:
        raise RuntimeError(f"Sign-in failed: {result.get('error')}")
    return result["access_token"]


def run_query(kql: str) -> list[dict]:
    """Run a KQL query and return each row as a dictionary."""
    response = requests.post(
        f"{API}/{os.environ['LOG_ANALYTICS_WORKSPACE_ID']}/query",
        headers={"Authorization": f"Bearer {get_token()}"},
        json={"query": kql},
        timeout=30,
    )
    response.raise_for_status()
    table = response.json()["tables"][0]
    columns = [column["name"] for column in table["columns"]]
    return [dict(zip(columns, row)) for row in table["rows"]]


def top_attackers(days: int = 30, limit: int = 10) -> list[dict]:
    """IPs with the most connections, excluding local test traffic."""
    # int() guarantees that only numbers can reach the query text.
    return run_query(f"""
        Cowrie_CL
        | where TimeGenerated > ago({int(days)}d)
        | where src_ip !in ("172.18.0.1", "127.0.0.1")
        | summarize connections = countif(eventid == "cowrie.session.connect"),
                    failed_logins = countif(eventid == "cowrie.login.failed"),
                    successful_logins = countif(eventid == "cowrie.login.success"),
                    last_seen = max(TimeGenerated)
          by src_ip
        | top {int(limit)} by connections desc
    """)


def overview(days: int = 7) -> dict:
    """Headline totals, counted the same way as the Sentinel workbook."""
    return run_query(f"""
        Cowrie_CL
        | where TimeGenerated > ago({int(days)}d)
        | where src_ip !in ("172.18.0.1", "127.0.0.1")
        | summarize total_events = count(),
                    unique_attackers = dcount(src_ip),
                    breaches = countif(eventid == "cowrie.login.success"),
                    last_event = max(TimeGenerated)
    """)[0]


def top_countries(days: int = 7, limit: int = 10) -> list[dict]:
    """Countries with the most connections, each placed at its busiest location."""
    return run_query(f"""
        Cowrie_CL
        | where TimeGenerated > ago({int(days)}d)
        | where src_ip !in ("172.18.0.1", "127.0.0.1")
        | where eventid == "cowrie.session.connect"
        | extend geo = geo_info_from_ip_address(src_ip)
        | extend country = tostring(geo.country),
                 latitude = toreal(geo.latitude),
                 longitude = toreal(geo.longitude)
        | extend country = iff(isempty(country), "Unknown", country)
        | summarize hits = count() by country, latitude, longitude
        | summarize connections = sum(hits),
                    arg_max(hits, latitude, longitude)
          by country
        | top {int(limit)} by connections desc
        | project country, connections, latitude, longitude
    """)


def top_passwords(days: int = 7, limit: int = 10) -> list[dict]:
    """Passwords tried most often in failed logins."""
    return run_query(f"""
        Cowrie_CL
        | where TimeGenerated > ago({int(days)}d)
        | where src_ip !in ("172.18.0.1", "127.0.0.1")
        | where eventid == "cowrie.login.failed"
        | extend password = extract(@"/(.*)\\] failed", 1, message)
        | summarize attempts = count() by password
        | top {int(limit)} by attempts desc
    """)


if __name__ == "__main__":
    for row in top_attackers():
        print(row)
