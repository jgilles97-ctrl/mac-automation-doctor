# Mac Automation Doctor Free Edition

A read-only, local-first macOS diagnostic utility for user LaunchAgents and background automation setups.

## Features in Free Edition
- **User LaunchAgents Diagnostic**: Scans `~/Library/LaunchAgents` plists for syntax errors, missing labels, missing executable files/scripts, broken symlinks, insecure write permissions, missing log/working directories, and duplicate labels.
- **System Snapshot**: Inspects disk space, memory pressure, swap usage, load average, and common shell/runtime availability (`python3`, `zsh`, `bash`, `node`, `ruby`, `perl`, `osascript`, `shortcuts`).
- **Clean JSON & Markdown Outputs**: Produces structured `report.json` and human-readable `report.md` diagnostic summaries locally.
- **Strict Safety Commitments**: Local-first, zero network calls, zero telemetry, zero model requirements, and no mutation of inspected launchd/system configuration or processes. The tool only creates the report files you request.

## Usage

### Run Free Scan
```bash
python3 mac_automation_doctor_free.py
```
By default, reports are written to `~/Desktop/Mac-Automation-Doctor-Free-Reports/YYYYMMDD-HHMMSS/`.

### Options
```bash
# Specify custom output directory
python3 mac_automation_doctor_free.py --output /path/to/report_dir

# Output Markdown report directly to terminal stdout
python3 mac_automation_doctor_free.py --stdout
```

## Paid v1 product link

The report includes a link to the separate paid v1 seller page. Set
`MAC_AUTOMATION_DOCTOR_PRO_URL` to change that link; this setting changes
only the URL and does not change the Free Edition's behavior.

This Free Edition does not make a feature comparison or promise what the paid
v1 includes. Check the current seller page for the exact contents, price,
requirements, and limitations.
