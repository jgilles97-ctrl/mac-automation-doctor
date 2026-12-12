# Mac Automation Doctor Free

**Your automation works in Terminal. Why does it fail in the background?**

Check the jobs in `~/Library/LaunchAgents` for a missing program, a broken settings file or a folder that no longer exists. Mac Automation Doctor Free writes two reports on your Mac. It leaves the jobs and their settings alone.

Checking a job installed for everyone on the Mac? The $9 edition also scans system-wide LaunchAgents and LaunchDaemons and flags duplicate job names across folders. [Get Mac Automation Doctor v1 on itch.io.](https://cenluma.itch.io/mac-automation-doctor)

## See what it reports

These screenshots use synthetic sample data. They show the real Free 1.0 report structure without exposing anyone's Mac, username, files, logs, or LaunchAgents.

| Summary | Example finding | Safety scope |
| --- | --- | --- |
| ![Synthetic Mac Automation Doctor summary](media/mac-automation-doctor-free-screenshot-01-summary.png) | ![Synthetic missing-program finding](media/mac-automation-doctor-free-screenshot-02-finding.png) | ![Mac Automation Doctor Free safety scope](media/mac-automation-doctor-free-screenshot-03-safety.png) |

**Common reason to use it:** a script works when you run it in Terminal, but the same job fails or produces no useful output when `launchd` runs it in the background.

## Download

**[Download Mac Automation Doctor Free 1.0.2](https://github.com/jgilles97-ctrl/mac-automation-doctor/releases/download/v1.0.2-free/mac-automation-doctor-free.zip)**

SHA-256: `7f9cdfdd5e8fe3e9d5e7b05197f27a737216bdb67a780d16bf88e2692db8bdc2`

[What changed in 1.0.2](https://github.com/jgilles97-ctrl/mac-automation-doctor/releases/tag/v1.0.2-free) · [Earlier releases](https://github.com/jgilles97-ctrl/mac-automation-doctor/releases)

The ZIP includes the Python script, a README and the usage terms. It does not unload services, stop processes, change job settings or apply repairs.

## What it checks

Mac Automation Doctor Free checks common failure points such as:

- LaunchAgent plist syntax and configuration problems;
- missing or invalid executables;
- duplicate launchd labels;
- missing working, output, or log directories;
- path and runtime-context problems;
- permissions that may prevent expected execution;
- local resource-pressure signals that can make background automation unreliable.

It is especially useful for the classic case where **a command works when you run it yourself, but the same automation does not behave correctly as a LaunchAgent**.

## Troubleshooting guides

If you want to understand the problem before running anything, start here:

- [LaunchAgent works in Terminal but not in launchd](docs/launchagent-works-in-terminal-not-launchd.md)
- [`launchctl bootstrap` failed: what to check before retrying](docs/launchctl-bootstrap-failed.md)
- [Why launchd cannot find a command that works in Terminal](docs/launchd-path-different-from-terminal.md)

These guides are intentionally useful without requiring a purchase or download.

## What it does *not* do

The diagnostic is intentionally conservative:

- no automatic repairs;
- no `sudo` requirement for its intended user-level scan;
- no process killing or service unloading;
- no telemetry;
- no cloud AI dependency;
- no network calls for diagnostic decisions.

It diagnoses and explains. You decide what to change.

## Quick start

1. Unzip the download. You’ll need macOS and Python 3.9 or later.
2. In Terminal, type `cd` followed by a space. Drag in the extracted folder and press Return.
3. Run `python3 mac_automation_doctor_free.py`.
4. Open the file shown after `report_md=`. A `PASS` means the report was written. Check `services_scanned` and `services_with_warnings` to see what the tool found.

The scan saves `report.md` and `report.json` together in a new folder under `~/Desktop/Mac-Automation-Doctor-Free-Reports/`. Use `--output DIR` to choose a folder. With `--stdout`, Terminal displays the report in place of the summary lines and both files are still saved.

## Common problems this can help investigate

- “My LaunchAgent works in Terminal but not in launchd.”
- “`launchctl bootstrap` failed and the error is not useful.”
- “My script cannot find a command when launchd runs it.”
- “My LaunchAgent writes no log/output.”
- “The plist looks right but the executable or directory is missing.”
- “Two jobs appear to be using the same label.”

## Free and the current $9 release

The **Free** edition is a useful no-cost, source-visible diagnostic for the current user's `~/Library/LaunchAgents`. It includes local system metrics and JSON/Markdown reports.

The separate paid [Mac Automation Doctor v1 release on itch.io](https://cenluma.itch.io/mac-automation-doctor) costs **$9 or more**. The recommended paid download is `mac-automation-doctor-v1.0.1.zip`. It expands the scan to the current user's `~/Library/LaunchAgents`, `/Library/LaunchAgents`, and `/Library/LaunchDaemons`. Running it with `--include-apple` also scans `/System/Library/LaunchAgents` and `/System/Library/LaunchDaemons`. It checks duplicate labels across the scopes it scans and includes the same local memory, swap, and home-disk summary plus JSON/Markdown reports.

The paid ZIP contains Python source and documentation. It requires Terminal and Python 3 at `/usr/bin/python3`. It has no signed app, interactive HTML report, scan history or sanitized support export.

[See a sample paid report with two jobs that share a name](https://cenluma.com/mac-automation-doctor-report/). The example uses fictional data.

AI helped with code, documentation and tests. The scan runs locally without calling an AI service.

## Privacy and safety

Free 1.0.2 no longer asks your Mac to list Shortcuts. Older Free JSON reports can include the first Shortcut name. Review both report files for job names, paths and other personal details before sharing. The scan sends no reports to Cenluma.

## Scope

This tool focuses on deterministic macOS background-automation diagnostics. It cannot guarantee a fix for every Apple security, MDM, sandbox, background-item, network, third-party-app, or permission problem, and it does not replace careful review of the specific automation you are troubleshooting.

## License / terms

See [TERMS.md](TERMS.md) for license and usage terms.

---

Built by **Cenluma** — practical local-first tools for automation, diagnostics, and everyday technology.