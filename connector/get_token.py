import os
import sys

import msal
from dotenv import load_dotenv

REQUIRED = ["AZURE_TENANT_ID", "AZURE_CLIENT_ID", "AZURE_CLIENT_SECRET"]

# One token per API: each token is only valid for a single audience.
SCOPES = {
    "Azure management": "https://management.azure.com/.default",
    "Log Analytics": "https://api.loganalytics.io/.default",
}

# Local development only: in Docker/Kubernetes there is no .env file and the
# variables are already set, so this call simply does nothing.
load_dotenv()

# Fail fast: report every missing or empty setting at once, by name only.
missing = [name for name in REQUIRED if not os.getenv(name)]
if missing:
    sys.exit(f"Missing required settings: {', '.join(missing)}")

print("Config OK")

# "Confidential" client: an app that is able to keep a secret.
app = msal.ConfidentialClientApplication(
    client_id=os.environ["AZURE_CLIENT_ID"],
    authority=f"https://login.microsoftonline.com/{os.environ['AZURE_TENANT_ID']}",
    client_credential=os.environ["AZURE_CLIENT_SECRET"],
)

for api, scope in SCOPES.items():
    result = app.acquire_token_for_client(scopes=[scope])

    # MSAL reports a failed sign-in in the result instead of raising.
    if "access_token" not in result:
        sys.exit(f"{api}: {result.get('error')}: {result.get('error_description')}")

    # Never print result itself: it contains the token.
    print(f"{api}: Token acquired, expires in {result['expires_in']} seconds")
