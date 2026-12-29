# Honeypot Connector

**Strangers keep trying to break into my server. This tells you who's trying hardest.**

My [SSH honeypot](../README.md) is a decoy server on Azure. It has one job: get attacked, and write everything down. In about three weeks it wrote down more than 569,000 log entries.

That's a lot of diary to read.

So I built this connector. It's a small Python service that signs in to Azure, asks the logs a sensible question, and hands back a short, tidy answer in JSON. You don't need to know KQL (Azure's query language). You don't need access to my Azure account, either. (Please don't take that personally.)

![Hand-drawn diagram: the connector gets a token from Entra ID, queries Log Analytics, and returns JSON to an analyst](architecture.jpg)

## How it works

Follow the orange arrows:

1. The connector shows its client ID and secret to Microsoft Entra ID.
2. Entra ID gives it an access token that lasts about an hour.
3. The connector sends a KQL query to Log Analytics, with the token attached.
4. Log Analytics does the counting and sends back the results.
5. You get JSON.

Steps 1 and 2 are the **OAuth 2.0 client credentials flow**. It's made for software that has to sign in when no human is around to do it.

(One note on the drawing: the honeypot sits outside the cloud, but in real life it runs on an Azure VM.)

## What you can ask it

| Endpoint | What you get |
|---|---|
| `GET /health` | Proof of life |
| `GET /top-attackers` | The busiest attacker IPs, with connections, failed logins, successful decoy logins and when each was last seen |
| `GET /overview` | Total events, unique attackers, breaches (successful decoy logins) and when the last event arrived |
| `GET /top-countries` | Where the connections come from, with coordinates for a map |
| `GET /top-passwords` | The passwords tried most often in failed logins |
| `GET /dashboard` | The three above in one answer, made for an e-paper display |
| `GET /docs` | A page where you can try it all in your browser |

The endpoints that return data take `days` (1 to 90). It defaults to 30 for `/top-attackers` and 7 for the rest. The three `/top-...` endpoints also take `limit` (1 to 100, default 10).

Here's the shape of an answer, with a made-up IP:

```json
[
  {
    "src_ip": "203.0.113.7",
    "connections": 3861,
    "failed_logins": 3849,
    "successful_logins": 9,
    "last_seen": "2026-12-22T11:24:52Z"
  }
]
```

## What it told me

The first time I ran it, six of the top ten attackers came from the same small block of IP addresses. Several had *identical* numbers, right down to the last failed login.

![Browser showing the JSON from /top-attackers, with six of the ten IPs starting 77.239.124](../screenshots/connector_top_attackers.png)

That doesn't look like a crowd. It looks like one tool wearing several hats. And it means that blocking one IP at a time would be a slow way to lose.

## Run it yourself

**You'll need** Python 3.12, a Log Analytics workspace with Cowrie logs in a table called `Cowrie_CL`, and an Entra ID app registration with a client secret.

Give the app these two roles, on that one workspace and nothing else:

- **Log Analytics Reader**, which all the data endpoints use today.
- **Microsoft Sentinel Reader**, for the incidents endpoint that's coming next. Skip it until then if you like.

**1. Install it** (PowerShell, from this folder):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**2. Create a file called `.env`** in this folder:

```
AZURE_TENANT_ID=
AZURE_CLIENT_ID=
AZURE_CLIENT_SECRET=
LOG_ANALYTICS_WORKSPACE_ID=
```

Fill in your own values. Git ignores this file, and it should stay that way.

**3. Check that sign-in works:**

```powershell
python get_token.py
```

You want to see `Token acquired` twice. The script never prints the tokens themselves.

**4. Start it:**

```powershell
uvicorn main:app --reload
```

Now open http://localhost:8000/docs and go meet your attackers.

## Or run it in Docker

Same connector, but you don't have to install Python. Create the `.env` file from step 2 first, then run this from this folder:

```powershell
docker build -t honeypot-connector:0.1.0 .
docker run --rm --env-file .env -p 127.0.0.1:8000:8000 honeypot-connector:0.1.0
```

Open http://localhost:8000/docs. Same attackers, new packaging.

The `127.0.0.1` part matters: it means only your own computer can reach the API.

## Put it on an e-paper display

I wanted to see this data without logging in to anything, so I gave it a screen. An ESP32 asks `/dashboard` for new numbers every hour and draws them on a 13.3" color e-paper display.

![The honeypot dashboard on an e-paper display](../screenshots/epaper_dashboard.jpg)

It's a proof of concept, and the code is here: [ESP32-E-Paper-Honeypot-Dashboard](https://github.com/educ8s/ESP32-E-Paper-Honeypot-Dashboard).

The display is a separate device, so the connector has to listen on your network, not just on your own computer:

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

Then allow port 8000 through your firewall, for your local network only. Don't forward it on your router: the connector doesn't check who's calling.

## When it doesn't work

| You see | Try this |
|---|---|
| `Missing required settings` | Something in `.env` is blank. The message tells you what. |
| `AADSTS7000215` | You probably copied the Secret ID. You need the secret's Value. |
| A `502` from a data endpoint | Look at the terminal. A `403` there usually means a missing role, and new roles can take a few minutes to start working. |
| An empty list | No attacks in that window. Try a bigger `days` value. |

## How it stays safe

A security tool that leaks secrets is just irony with a README. So:

- **It can look, but it can't touch.** Both roles are read-only and cover a single workspace.
- **Secrets stay out of the code and the Docker image.** They arrive as environment variables when it starts.
- **The container doesn't run as root.** If someone breaks in, they get less to play with.
- **Callers can't write their own queries.** They choose two numbers, and both are checked before they go anywhere near KQL.
- **Errors stay boring.** Callers get a generic message. The details go to the server's log.

## What it doesn't do yet

It would be easy to leave this part out. But you'd find out anyway.

- **It doesn't check who's calling.** Anyone who can reach the API can read the results, so keep it on your own machine, or on a home network you trust.
- **It still relies on a client secret.** In production on Azure, I'd use a managed or workload identity, so there's no secret to steal.
- **It has no automated tests.** I've checked it by hand against real data.

**Coming next:** Kubernetes. After that: Sentinel incidents, single-session timelines and IP reputation from AbuseIPDB.

Meanwhile, somebody out there is trying `admin123`. Again.
