# Mac Automation Doctor Free

**Your automation works in Terminal. Why does it fail in the background?**

Mac Automation Doctor Free is a local, read-only troubleshooting tool for macOS LaunchAgents and background automation. It looks for common deterministic problems that can make a script or scheduled job work manually but fail when `launchd` runs it.

Checking a job installed for everyone on the Mac? The $9 edition also scans system-wide LaunchAgents and LaunchDaemons and flags duplicate job names across folders. [Get Mac Automation Doctor v1 on itch.io.](https://cenluma.itch.io/mac-automation-doctor)

## See what it reports

These screenshots use synthetic sample data. They show the real Free 1.0 report structure without exposing anyone's Mac, username, files, logs, or LaunchAgents.

| Summary | Example finding | Safety scope |
| --- | --- | --- |
| ![Synthetic Mac Automation Doctor summary](media/mac-automation-doctor-free-screenshot-01-summary.png) | ![Synthetic missing-program finding](media/mac-automation-doctor-free-screenshot-02-finding.png) | ![Mac Automation Doctor Free safety scope](media/mac-automation-doctor-free-screenshot-03-safety.png) |

**Common reason to use it:** a script works when you run it in Terminal, but the same job fails or produces no useful output when `launchd` runs it in the background.

## Download

**[Download Mac Automation Doctor Free 1.0.1](https://github.com/jgilles97-ctrl/mac-automation-doctor/releases/download/v1.0.1-free/mac-automation-doctor-free.zip)**

SHA-256: `55fce46b48c0fb59a630def9208ddca69153ec144d5394734dc6446ebdce1438`

The ZIP contents are inspectable source files and documentation. The diagnostic is read-only: it reports likely causes and does not unload services, kill processes, edit plists, or apply repairs.

The release ZIP is the easiest download. The source is also available in this repository for inspection.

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

1. Download and unzip the release.
2. Make sure Python 3.9 or newer is available on the Mac.
3. Run the included diagnostic from Terminal.
4. If you use `--stdout`, the Markdown report is also printed in Terminal, but the tool still writes both `report.md` and `report.json` to the default timestamped report folder or the directory supplied with `--output`.
5. Review the findings before making any manual changes.

The tool is designed for people who use LaunchAgents, scripts, local automation, developer tools, or background jobs and want a safer first troubleshooting pass before editing system configuration.

## Common problems this can help investigate

- “My LaunchAgent works in Terminal but not in launchd.”
- “`launchctl bootstrap` failed and the error is not useful.”
- “My script cannot find a command when launchd runs it.”
- “My LaunchAgent writes no log/output.”
- “The plist looks right but the executable or directory is missing.”
- “Two jobs appear to be using the same label.”

## Free and the current $9 release

The **Free** edition is a useful no-cost, source-visible diagnostic for the current user's `~/Library/LaunchAgents`. It includes local system metrics and JSON/Markdown reports.

The separate paid [Mac Automation Doctor v1 release on itch.io](https://cenluma.itch.io/mac-automation-doctor) is listed at **$9 or more** and is described there as a frozen QA release. It expands the scan to the current user's `~/Library/LaunchAgents`, `/Library/LaunchAgents`, and `/Library/LaunchDaemons`. Running it with `--include-apple` also scans `/System/Library/LaunchAgents` and `/System/Library/LaunchDaemons`. It checks duplicate labels across the scopes it scans and includes the same local memory, swap, and home-disk summary plus JSON/Markdown reports.

The v1 download is a ZIP of Python source and documentation, not a signed `.app`; its included README shows how to run it with `/usr/bin/python3`. This current v1 does **not** include interactive HTML reports, historical comparisons/diffs, or sanitized support-bundle export.

The tool makes no network or AI/model calls at runtime. This README discloses AI assistance for drafting, organization, and testing support.

## Privacy and safety

Diagnostics run locally. The Free tool does not send diagnostic data to Cenluma or an AI service. As with any troubleshooting output, inspect files before sharing them with another person or service.

## Scope

This tool focuses on deterministic macOS background-automation diagnostics. It cannot guarantee a fix for every Apple security, MDM, sandbox, background-item, network, third-party-app, or permission problem, and it does not replace careful review of the specific automation you are troubleshooting.

## License / terms

See [TERMS.md](TERMS.md) for license and usage terms.

---

Built by **Cenluma** — practical local-first tools for automation, diagnostics, and everyday technology.