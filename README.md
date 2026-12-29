# Azure SSH Honeypot & Cloud SIEM Lab

A deliberately exposed SSH honeypot in **Microsoft Azure**, built with **Terraform**. Bots and attackers find the public IP, try to log in and run commands. **Cowrie** (in Docker) records everything inside a fake shell. Logs flow through the **Azure Monitor Agent** into **Log Analytics**, where **Microsoft Sentinel** is used for KQL threat hunting, detection rules and incidents.

One `terraform apply` builds the lab. One `terraform destroy` removes it.

![Status](https://img.shields.io/badge/status-in%20progress-yellow)
![Azure](https://img.shields.io/badge/cloud-Azure-0078D4)
![Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC)
![Sentinel](https://img.shields.io/badge/SIEM-Microsoft%20Sentinel-0078D4)

---

## 📊 Threat Analysis

**→ [Read the full threat analysis](ANALYSIS.md)**

Findings from live attacker traffic, each with the KQL query and a screenshot: a rotating multi-subnet brute-force botnet (fixed 1287-attempt wordlist per IP), the most-tried passwords and usernames, confirmed decoy-credential intrusions, malware-delivery attempts, attacker objectives (cryptomining, router and GSM-modem targeting, messenger theft), and observed honeypot-evasion.

**→ [Read a full incident investigation](INCIDENT-REPORT.md)**

A single Tor-anonymized session taken from detection to verdict: timeline, indicators of compromise, verified threat-intel enrichment, MITRE ATT&CK mapping, severity assessment, and defensive recommendations.

---

## Live SOC Dashboard

A Microsoft Sentinel Workbook built on the honeypot data: a global attack-origin map, headline stats (events, unique attackers, breaches), attack volume over time, top credential pairs, top passwords/usernames, and post-breach commands.

![Honeypot Threat Dashboard - attack map & stats](screenshots/workbook_1.png)

![Honeypot Threat Dashboard - credentials & post-breach commands](screenshots/workbook_2.png)

---

## Detections (MITRE ATT&CK)

Seven custom Microsoft Sentinel analytics rules, all live, mapped across six ATT&CK tactics — brute force (T1110), decoy-credential use (T1078), malware delivery (T1105), honeypot-evasion probing (T1082), cryptomining (T1496), router/GSM targeting (T1018), and credential theft (T1555). Each maps the source IP as an investigable entity and raises incidents automatically.

![Sentinel analytics rules](screenshots/sentinel_rules.png)

---

## Automation & Response (SOAR)

A **Logic App playbook** (`Enrich-Incident-AbuseIPDB`) that turns a raw incident into an investigated one with no analyst action. On incident creation it reads every IP entity, queries the **AbuseIPDB** reputation API, and posts a structured comment per IP straight onto the incident: abuse confidence score, country, ISP, usage type, total reports and Tor-exit status. An **automation rule** (trigger: when incident is created) runs it automatically on every new incident. Incidents with no IP entity are skipped silently, with no error and no failed runs.

A second playbook (`Notify-HighSeverity-Incident`) emails the analyst the moment a High or Critical incident opens, with the severity, title and a link straight to the case. A severity-conditioned automation rule keeps the noise down: Low and Medium incidents never trigger a notification.

![AbuseIPDB enrichment comments on an incident](screenshots/soar_enrichment.png)

This is the detect → **investigate** loop automated: the first lookup a SOC analyst would do by hand on each attacker IP now happens in under a second, before anyone opens the case.

---

## Connector (Python API)

**→ [See the connector](connector/README.md)**

A small **Python + FastAPI** service that makes the honeypot data available to other tools. It signs in to Azure with **OAuth 2.0 client credentials** (read-only roles on a single workspace), runs a KQL query against `Cowrie_CL`, and returns the top attackers, countries, passwords and overall totals as JSON. It's packaged as a **Docker** image that runs as a non-root user with no secrets inside. Kubernetes deployment is next.

![Connector architecture: token from Entra ID, query to Log Analytics, JSON to the analyst](connector/architecture.jpg)

### E-paper display (proof of concept)

**→ [See the display project](https://github.com/educ8s/ESP32-E-Paper-Honeypot-Dashboard)**

An **ESP32** asks the connector for new data every hour and draws it on a 13.3" color e-paper display, so I can check on the honeypot without logging in to Azure.

![Honeypot dashboard on an e-paper display](screenshots/epaper_dashboard.jpg)

---

## Progress

**Overall:** `▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░` **81%** (114 of 141 tasks) · last updated 29 Dec 2026

| Phase | Milestone | Progress | Status |
|---|---|---|---|
| 0. Safety guardrails | M0 Account security & cost control | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| 1. Infrastructure | M1 Azure networking | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| | M2 Ubuntu VM deployment | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| | M3 Linux & network administration | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| 2. Automation & honeypot | M4 Terraform | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| | M5 Docker fundamentals | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| | M6 Cowrie SSH honeypot | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| | M6.5 Decoy data (honeytokens) | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| 3. Monitoring & SIEM | M7 Azure Monitor & Log Analytics | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| | M8 KQL | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| | M9 Microsoft Sentinel | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| 4. SOC skills | M10 Threat detection & MITRE ATT&CK | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| | M11 SOC investigation report | `▓▓▓▓▓▓▓▓▓▓` 100% | ✅ Done |
| 5. Automation & Response | M12 SOAR (playbooks & automation) | `▓▓▓▓▓▓▓░░░` 71% | 🔄 In progress |
| 6. Portfolio | M13 Final documentation | `░░░░░░░░░░` 0% | ⬜ |
| 7. Security connector | M14 Python connector (OAuth 2.0, Docker, Kubernetes) | `▓▓▓▓▓░░░░░` 50% | 🔄 In progress |

Full checklist: [`tasks.md`](tasks.md)

---

## Why I'm building it

A portfolio project for my move into cybersecurity (target role: **SOC Analyst**). It shows three skills that are hard to prove on a CV:

- **Cloud:** designing and running real infrastructure in Azure
- **Infrastructure as Code:** every resource defined and rebuilt from Terraform
- **Security operations:** real attack data in a SIEM, KQL hunting, detections and an incident report

---

## Architecture

![Architecture](diagram.png)

---

## Security design

- **Identity:** MFA on the Azure account (also required by Azure for CLI and IaC tools); SSH keys only for admin access
- **Inbound:** port 22 open as bait; port 2222 limited to my current admin IP (see below)
- **Host firewall:** `ufw` default-deny inbound, only 2222 allowed (second layer behind the NSG)
- **Outbound:** default-deny NSG, so the VM can't be used to attack others (only Azure Monitor, Entra ID and HTTP/S for updates allowed)
- **Isolation:** Cowrie runs in Docker as non-root; attacker commands never touch the real system
- **Data:** no real secrets on the VM; decoy credentials are fake and traceable

### Admin access with a dynamic IP

Azure NSGs can't filter by country, only by IP ranges and service tags. My home connection has a dynamic IP, so:

- Port 2222 allows **only my current public IP as a `/32`**, held in the Terraform variable `admin_source_ips`
- If my IP changes, I update the rule (portal, Azure CLI or `terraform apply`). It takes under a minute, and I can never be locked out, because the Azure portal doesn't depend on my IP
- **Key-only SSH** on port 2222: `PasswordAuthentication no`, `PermitRootLogin no`
- Optional second layer on the VM: `fail2ban`

```bash
# From my own computer (not Cloud Shell, which would return Azure's IP)
az network nsg rule update -g rg-honeypot-lab --nsg-name nsg-honeypot \
  -n Allow-Admin-SSH-2222 --source-address-prefixes "$(curl -s ifconfig.me)/32"
```

### Keeping my IP out of the repo

My home IP is personal data and the only address allowed to reach real SSH, so it's never committed:

- The real value lives in `terraform.tfvars`, which is in `.gitignore`
- The repo has `terraform.tfvars.example` with a documentation placeholder (`203.0.113.10/32`)
- Home IPs are blurred in screenshots

---

## Cost

| | |
|---|---|
| Region | East US |
| VM size | `Standard_B2ats_v2` for the run (B1s/B2s were blocked on the new subscription) |
| Temporary build VM | `Standard_D2als_v6` (~$0.08/h, stopped when not in use) while the Basv2 vCPU quota request (0 → 4) is pending |
| Infrastructure | **~$12.25/month** (24/7) |
| Planned run | 1 month of data collection, then `terraform destroy` |
| Expected total | **~$12–22** |
| Guardrails | Monthly budget with 50/80/100% and forecast alerts |

Details: [`docs/01-cost-estimate.md`](docs/01-cost-estimate.md)

---

## Tech stack

Microsoft Azure · Terraform (azurerm) · Ubuntu 24.04 · Docker · Cowrie · Azure Monitor Agent · Data Collection Rules · Log Analytics · Microsoft Sentinel · KQL · Azure CLI · Python · FastAPI · OAuth 2.0 (MSAL)

## Documentation

- [`project_description.md`](project_description.md): full design
- [`tasks.md`](tasks.md): learning roadmap
- [`connector/README.md`](connector/README.md): Python connector, setup and security choices
- [`docs/00-account-setup.md`](docs/00-account-setup.md): Milestone 0 notes
- [`docs/01-cost-estimate.md`](docs/01-cost-estimate.md): cost estimate
- [`docs/02-networking.md`](docs/02-networking.md): Milestones 1–2, network, NSG rules, VM and firewall tests

## Repository safety

No secrets, keys, personal IP addresses, `.tfvars` or Terraform state are committed (`.gitignore` covers `*.tfvars`, `*.tfstate*` and `.terraform/`). The honeypot only observes; it never attacks back.