# Coasty Cybersecurity - Vulnerability Triage Console

**A Hackathon Submission for [Coasty AI](https://coasty.ai/)**

This repository contains a fully autonomous Cybersecurity Agent built on Coasty. It executes a **60+ step real-world enterprise workflow**: triaging a backlog of incoming vulnerabilities (CVEs). 

It autonomously navigates the National Vulnerability Database (NVD), finds 12 specific CVE records, opens their detail pages, and audits their CVSS V3/V4 Severity scores just like a human SOC analyst would.

## 🚀 The Workflow (60+ Steps)
1. **Initialize**: Opens Chrome, navigates to the National Vulnerability Database (`https://nvd.nist.gov/vuln/search`).
2. **Audit Loop**: Iterates through 12 critical vulnerabilities (e.g. Log4j, Heartbleed, PrintNightmare).
   - Clears the search box.
   - Types the CVE ID and clicks Search.
   - Visually locates and clicks the corresponding CVE link in the search results table.
   - Scrolls down the detail record to review the CVSS Severity score.
   - Uses the browser 'Back' button to return to the search page.
3. **Telemetry**: Synthesizes every visual frame into an `audit_replay.gif` demonstrating the AI's autonomous control.

## 🛠️ How to Run Locally

Because Coasty's backend servers often experience high load, this script uses **Coasty's Local Mode**. The AI still makes the decisions in the cloud, but the script takes physical control of your local mouse and keyboard to execute them securely and immediately.

### Prerequisites
1. **Python 3.12** and `uv` installed.
2. Set your Coasty API Key:
   ```powershell
   $env:COASTY_API_KEY="sk-coasty-live-..."
   ```

### Execution
1. Double click `RUN_CVE_AUDIT.bat` or run:
   ```powershell
   .\RUN_CVE_AUDIT.bat
   ```
2. **WARNING**: The AI will physically take control of your mouse. Do NOT touch your mouse or keyboard while the audit is running.
3. To emergency abort, move your mouse to any of the 4 extreme corners of your screen.

## 🎥 Output
Once the script completes all 12 goals, it generates an `cve_audit_replay.gif` in the root folder, compiling every decision frame the model looked at.

*Built for the Coasty S26 Hackathon.*
