# Azure SSH Honeypot & Cloud SIEM Lab
## Cybersecurity Learning Roadmap

**Goal:** Build a functional Azure SSH honeypot, integrate it with Microsoft Sentinel, and develop practical SOC Analyst skills.

**Approach:** Learn → Build → Break → Troubleshoot → Document.

---

# Phase 0 — Safety Guardrails

## Milestone 0: Account Security and Cost Control

- [x] Enable MFA on the Azure account.
- [x] Create a budget with alerts at 50%, 80% and 100%.
- [x] Define the tag plan: `Project`, `Owner`, `Environment`, `CostCenter`, `AutoDelete`.
- [x] Choose the Azure region and confirm `Standard_B1s` / `Standard_B2s` availability there.
- [x] Use the Azure Pricing Calculator to estimate VM, disk, public IP and log ingestion costs.
- [x] Find your current public IP and decide on `admin_source_ips` (your IP as `/32`, and/or your Greek ISP prefixes).

**Completion criteria:** The account is protected with MFA, spending is capped by alerts and you know roughly what the lab costs per month.

---

# Phase 1 — Infrastructure Fundamentals

## Milestone 1: Azure Networking

- [x] Create an Azure account and understand the subscription structure.
- [x] Create a Resource Group (`rg-honeypot-lab`).
- [x] Create a Virtual Network (`10.0.0.0/16`).
- [x] Create a subnet (`10.0.1.0/24`).
- [x] Create a Network Security Group (NSG).
- [x] Configure inbound security rules (2222 from `admin_source_ips` only; the 22-from-Any bait rule is added in Milestone 6 when Cowrie is running).
- [x] Configure outbound security rules (allow `AzureMonitor`, `AzureActiveDirectory`, 80/443; deny 22, 23, 25, 445, 3389; deny all else).
- [x] Test network connectivity and firewall behavior.

**Completion criteria:** Understand how network traffic reaches an Azure VM and how an NSG filters that traffic.

## Milestone 2: Ubuntu VM Deployment

- [x] Deploy Ubuntu Server 24.04 LTS.
- [x] Select an appropriate VM size (e.g. Standard_B1s, subject to regional availability).
- [x] Create an SSH key pair.
- [x] Configure SSH key authentication.
- [x] Assign a public IP address.
- [x] Connect to the VM from your local computer.
- [x] Move the real `sshd` to port 2222 (on Ubuntu 24.04, SSH uses `ssh.socket`: change the port there or disable socket activation, not only `sshd_config`).
- [x] Confirm you can log in on port 2222 **before** closing your session on port 22.
- [x] Disable password authentication and root login in `sshd_config`.
- [x] Update Ubuntu packages.
- [x] Install basic administration tools.

**Completion criteria:** Successfully administer your Azure VM remotely using SSH keys.

## Milestone 3: Linux and Network Administration

- [x] Inspect authentication logs.
- [x] Configure and test firewall rules.

**Completion criteria:** Diagnose common Linux administration and network connectivity problems independently.

---

# Phase 2 — Infrastructure Automation and Honeypot

## Milestone 4: Terraform

- [x] Install Terraform.
- [x] Create `.gitignore` for state, `.tfvars` and `.terraform/` **before** the first `terraform apply`.
- [x] Recreate the Resource Group using Terraform.
- [x] Recreate the VNet and subnet.
- [x] Recreate the NSG and security rules.
- [x] Recreate the public IP, NIC and VM.
- [x] Organize configuration into separate `.tf` files.
- [x] Use variables and `.tfvars` files (including `admin_source_ips`).
- [x] Apply the tag plan to every resource with a shared `tags` block.

**Completion criteria:** Deploy and destroy the Azure infrastructure using Terraform.

## Milestone 5: Docker Fundamentals

- [x] Install Docker.
- [x] Run your first container.
- [x] Create a custom Dockerfile.
- [x] Use Docker Compose.
- [x] Inspect container logs.
- [x] Run containers as non-root users.
- [x] Harden the Cowrie container (non-root, read-only where possible, resource limits).

**Completion criteria:** Build, run, inspect and secure your own Docker container.

## Milestone 6: Cowrie SSH Honeypot

- [x] Deploy Cowrie using Docker.
- [x] Configure the fake SSH environment.
- [x] Connect to the honeypot using an SSH client.
- [x] Generate test login attempts.
- [x] Execute commands in the fake shell.
- [x] Inspect Cowrie JSON logs.
- [x] Customize the fake filesystem.

**Completion criteria:** Operate a Cowrie honeypot and understand the events it records.

## Milestone 6.5: Decoy Data (Honeytokens)

- [x] Customize Cowrie's fake filesystem so it looks like a real, used server.
- [x] Plant a believable `.bash_history`.
- [x] Plant fake config files with fake credentials (e.g. `/var/www/.env`, `config.php`).
- [x] Create fake AWS keys with Canarytokens.org and plant them.
- [x] Use unique values per decoy so each one can be traced.
- [x] Never use real credentials of any kind.
- [x] Verify decoy file access appears in the Cowrie logs.

**Completion criteria:** Attackers who explore the fake system find believable decoys, and any decoy that is read or used can be detected.

---

# Phase 3 — Monitoring and SIEM

## Milestone 7: Azure Monitor and Log Analytics

- [x] Check current Log Analytics and Sentinel pricing and any free trial.
- [x] Create a Log Analytics Workspace.
- [x] Set log retention to match your budget.
- [x] Install AMA on the VM.
- [x] Configure a DCR.
- [x] Collect Linux system logs. *(Syslog via AMA, dcr-syslog-auth → Syslog table; monitors the real admin SSH on port 2222)*
- [x] Configure Cowrie log ingestion.
- [x] Verify that logs arrive in Log Analytics. *(confirmed 24 Nov — `Cowrie_CL` returning events end-to-end)*

**Completion criteria:** Retrieve real Linux and honeypot events from Log Analytics.

## Milestone 8: Kusto Query Language (KQL)

- [x] Query failed SSH authentication attempts.
- [x] Identify the most active source IP addresses. *(found coordinated `109.160.32.0/24` subnet — 3 IPs, identical counts)*
- [x] Identify frequently attempted usernames. *(also top passwords — `123456` leads; app-targeting users like `frappe`, `minecraft`)*
- [x] Analyze attacker activity over time. *(hourly timechart — bursty, automated-campaign pattern)*
- [x] Build an attack timeline.
- [x] Save useful queries in the GitHub repository. *(kql/cowrie-hunting-queries.kql + ANALYSIS.md write-up)*

**Completion criteria:** Write KQL queries that answer meaningful security questions using real honeypot data.

## Milestone 9: Microsoft Sentinel

- [x] Connect Sentinel to your Log Analytics Workspace. *(onboarded to the unified Defender portal)*
- [x] Create a brute-force detection rule. *(scheduled rule, >20 failed logins/IP/hr, IP entity mapped, MITRE T1110)*
- [x] Create a suspicious login detection rule. *(Decoy login success, T1078)*
- [x] Create a suspicious command execution detection rule. *(miner T1496, router/GSM T1018, Telegram T1555, evasion probe T1082)*
- [x] Create a decoy access detection rule (attacker reads a honeytoken file). *(Telegram tdata access + decoy-credential detections)*
- [x] Send Canarytokens alerts to your email (optionally into Sentinel). *(Canarytokens.org emails on trigger)*
- [x] Configure incident generation.
- [x] Investigate generated incidents. *(Case 20 triaged to closure — True Positive, 4 IPs correlated across AS47890/AS13489/AS48090 + the 109.160.32.0/24 campaign)*
- [x] Create a Sentinel workbook. *(Honeypot Threat Dashboard — stat tiles, attack map, time series, credentials, commands)*
- [x] Visualize attacker IPs and activity. *(global attack-origin map via geo_info_from_ip_address)*

**Completion criteria:** Detect suspicious honeypot activity and generate incidents in Microsoft Sentinel.

---

# Phase 4 — SOC Analyst Skills

## Milestone 10: Threat Detection and MITRE ATT&CK

- [x] Identify suspicious usernames and passwords.
- [x] Detect fake successful SSH logins. *(Decoy login rule, T1078)*
- [x] Identify suspicious commands.
- [x] Investigate `wget` and `curl` activity. *(Malware delivery rule, T1105)*
- [x] Map observed behavior to relevant ATT&CK techniques. *(7 rules across 6 tactics)*
- [x] Create at least three meaningful detection rules. *(7 live rules)*
- [x] Test detections using controlled honeypot activity.
- [x] Document detection logic and expected results. *(ANALYSIS.md, INCIDENT-REPORT.md, kql/)*

**Completion criteria:** Build and explain at least three working security detections based on observed behavior.

## Milestone 11: SOC Investigation

- [x] Select an interesting honeypot session.
- [x] Identify the source IP address.
- [x] Enrich the IP with available threat intelligence. *(confirmed Tor exit, AS215125)*
- [x] Analyze authentication attempts.
- [x] Reconstruct the attack timeline.
- [x] Examine executed commands.
- [x] Investigate attempted downloads.
- [x] Identify possible attacker objectives.
- [x] Assess severity and potential impact.
- [x] Map observed activity to MITRE ATT&CK.
- [x] Document evidence and findings.
- [x] Recommend defensive actions.
- [x] Write a complete incident investigation report. *(INCIDENT-REPORT.md — 192.42.116.98)*

**Completion criteria:** Produce a professional incident investigation report based on actual honeypot activity.

---

# Phase 5 — Automation and Response (SOAR)

## Milestone 12: Security Orchestration, Automation and Response

- [x] Create an automation rule to auto-triage incidents (tag by detection, set owner/severity).
- [x] Build an enrichment playbook (Logic App): on incident creation, look up the attacker IP reputation (AbuseIPDB/VirusTotal) and post it as an incident comment.
      - `Enrich-Incident-AbuseIPDB`: trigger on incident → Entities-Get IPs → For each IP → HTTP GET AbuseIPDB → Add comment (V3).
      - One structured comment per IP: abuse score, country, ISP, usage type, total reports, Tor status.
      - Troubleshooting that made it work: single `For each` (HTTP + Add comment in the same loop, not two loops); correct entity casing (`address`, handled with `coalesce`); `Microsoft Sentinel Responder` role on the playbook's managed identity (fixed 403 write-back); loop `concurrency = 1` (fixed 409 conflict on parallel comment writes).
- [x] Build a notification playbook: send an email/Teams alert on High/Critical incidents.
      - `Notify-HighSeverity-Incident`: incident trigger -> Send an email (V2) via Outlook.com, subject/body built from dynamic fields (Severity, Incident Title, Description, Incident URL).
      - Automation rule (Standard, condition Severity = High OR Critical) runs it automatically; Low/Medium stay quiet.
- [x] Attach playbooks to analytics or automation rules so they run automatically.
      - Automation rule `Enrich-Incident-AbuseIPDB` (trigger: when incident is created) runs the enrichment playbook on every new incident, no analyst action.
      - Graceful degradation: incidents with no IP entity run clean (Entities-Get IPs returns empty -> For each runs 0 times -> success, no comment, no failed runs).
- [x] Test the end-to-end SOAR flow with a controlled event.
      - Verified on a real incident (ID 5001, SSH brute-force): auto-triage tags applied, enrichment playbook posted AbuseIPDB comments on all 3 attacker IPs automatically. Notification confirmed via manual run; auto-fires on the next real High/Critical.
      - Severity filter proven: Medium incidents correctly receive no email.
- [ ] Measure impact: count incidents auto-enriched and estimate analyst time saved per incident.
- [ ] Document the automation: triggers, actions, and the automation rules behind each playbook.

**Completion criteria:** Incidents are automatically triaged, enriched, and notified by severity — demonstrating the detect → investigate → notify loop with sound operational judgment.

---

# Phase 6 — Portfolio Project

## Milestone 13: Complete the GitHub Portfolio

- [ ] Organize the GitHub repository (`terraform/`, `docker/`, `cowrie/`, `kql/`, `sentinel/`, `docs/`).
- [ ] Keep milestone notes in `docs/`.
- [ ] Add a repository description and topics on GitHub.
- [ ] Write a comprehensive README.
- [ ] Document the project objectives.
- [ ] Create an architecture diagram.
- [ ] Document Azure infrastructure.
- [ ] Include Terraform configuration.
- [ ] Include Docker configuration.
- [ ] Include Cowrie configuration.
- [ ] Include useful KQL queries.
- [ ] Include Sentinel analytics rules.
- [ ] Include screenshots of real detections and incidents.
- [ ] Include the SOC investigation report.
- [ ] Document security decisions and limitations.
- [ ] Document deployment and teardown instructions.
- [ ] Review the repository for secrets and sensitive information.
- [ ] Publish final project findings.

**Completion criteria:** Someone reviewing your GitHub repository can understand the architecture, reproduce the lab and evaluate your security analysis skills.

---

# Phase 7 — Security Connector

## Milestone 14: Python Connector (OAuth 2.0, Docker, Kubernetes)

- [x] Register the connector in Entra ID with read-only roles on a single workspace.
- [x] Sign in with OAuth 2.0 client credentials using MSAL for Python.
- [x] Query `Cowrie_CL` through the Log Analytics API.
- [x] Build a FastAPI service with `/health` and `/top-attackers`, including input validation.
- [x] Package it as a Docker image that runs as non-root with no secrets inside.
- [x] Write the connector README with an architecture diagram.
- [x] Add `/overview`, `/top-countries`, `/top-passwords` and `/dashboard`, and show the data on an ESP32 e-paper display.
- [ ] Deploy it to a local Kubernetes cluster (`kind`).
- [ ] Turn the Kubernetes YAML into a Helm chart.
- [ ] Add automated tests.
- [ ] Add a GitHub Actions pipeline: test, build and scan the image.
- [ ] Add `/incidents` (Microsoft Sentinel incidents).
- [ ] Add `/sessions/{id}` (timeline of one Cowrie session).
- [ ] Enrich attacker IPs with AbuseIPDB, with caching and retries.

**Completion criteria:** The connector runs in Kubernetes from a Helm chart, is tested and scanned automatically, and I can explain every part of it.

---

# Recommended Daily Study Routine

For approximately 90 minutes per day:

| Activity | Time |
|---|---:|
| Learn theory and documentation | 20 min |
| Hands-on exercises | 50 min |
| Notes and documentation | 20 min |

# Learning Principles

1. Don't blindly copy commands. Understand what each command does.
2. Build everything yourself before asking AI to generate configurations.
3. Break things deliberately and practice troubleshooting.
4. Document mistakes and solutions.
5. Don't move to the next milestone until you understand the current one.
6. Keep Azure costs under control. Destroy resources when they are not needed.
7. Prioritize a working, documented project over unnecessary complexity.

# Final Objective

By completing these milestones, you will have:

- Practical Linux administration experience.
- Azure networking and infrastructure knowledge.
- Infrastructure as Code experience with Terraform.
- Containerization experience with Docker.
- Hands-on honeypot experience with Cowrie.
- Log collection and analysis experience.
- KQL querying skills.
- Microsoft Sentinel SIEM experience.
- Security detection and incident investigation experience.
- A documented cybersecurity portfolio project.

**First task: Complete Milestone 0 — Account Security and Cost Control.**

Then move to Milestone 1: learn the fundamentals, build the network manually in Azure, test it and document what you learned before moving on to the VM.