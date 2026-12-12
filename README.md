# Mac Automation Doctor Free

**Your automation works in Terminal. Why does it fail in the background?**

Check the jobs in `~/Library/LaunchAgents` for a missing program, a broken settings file or a folder that no longer exists. Mac Automation Doctor Free writes two reports on your Mac. It leaves the jobs and their settings alone.

Checking a job installed for everyone on the Mac? The $9 edition also scans system-wide LaunchAgents and LaunchDaemons and flags duplicate job names across folders. [Get Mac Automation Doctor v1 on itch.io.](https://cenluma.itch.io/mac-automation-doctor)

## See what it reports

These examples use fictional jobs and the original Free 1.0 layout. [See what a missing helper looks like in Free 1.0.3](docs/launchagent-after-uninstall.md#what-a-missing-program-looks-like).

| Summary | Example finding | Safety scope |
| --- | --- | --- |
| ![Synthetic Mac Automation Doctor summary](media/mac-automation-doctor-free-screenshot-01-summary.png) | ![Synthetic missing-program finding](media/mac-automation-doctor-free-screenshot-02-finding.png) | ![Mac Automation Doctor Free safety scope](media/mac-automation-doctor-free-screenshot-03-safety.png) |

**Common reason to use it:** a script works when you run it in Terminal, but the same job fails or produces no useful output when `launchd` runs it in the background.

## Download

**[Download Mac Automation Doctor Free 1.0.3](https://github.com/jgilles97-ctrl/mac-automation-doctor/releases/download/v1.0.3-free/mac-automation-doctor-free.zip)**

SHA-256: `2935115520cff44b808ea43ede469d7c26a59e2492a1ddbb4dd1509250f44aa2`

[What changed in 1.0.3](https://github.com/jgilles97-ctrl/mac-automation-doctor/releases/tag/v1.0.3-free) · [Earlier releases](https://github.com/jgilles97-ctrl/mac-automation-doctor/releases)

The ZIP includes the Python script, a README and the usage terms. It does not unload services, stop processes, change job settings or apply repairs.

## What it checks

- **Which job is this?** Free compares the actual `Label` values. It flags a repeated label and reports missing labels separately.
- **Is the program still there?** An absolute path can point to a missing program or a broken link. Free marks a command as unverified when it can't establish the location.
- **Can the job use its folders?** Check whether the working directory and the folders for its logs exist. The scan also flags some permission problems.
- **Could it read the settings?** A malformed file gets an entry of its own. If a folder couldn't be listed, the report calls out the incomplete scan.

A report describes the files at scan time. It can't tell you whether macOS loaded the job or when it last ran.

## Troubleshooting guides

You can work through these checks without a download.

- [Did uninstalling an app leave a LaunchAgent behind?](docs/launchagent-after-uninstall.md)

- [LaunchAgent works in Terminal but not in launchd](docs/launchagent-works-in-terminal-not-launchd.md)
- [`launchctl bootstrap` failed: what to check before retrying](docs/launchctl-bootstrap-failed.md)
- [Why launchd cannot find a command that works in Terminal](docs/launchd-path-different-from-terminal.md)

## What it does *not* do

The tool writes reports. It leaves running processes and job settings alone. It needs no administrator password and has no telemetry. The scan makes no web or AI requests. macOS handles file access, including paths on mounted volumes.

## Quick start

1. Unzip the download. You’ll need macOS and Python 3.9 or later.
2. In Terminal, type `cd` followed by a space. Drag in the extracted folder and press Return.
3. Run `python3 mac_automation_doctor_free.py`.
4. Open the file shown after `report_md=`. A `PASS` means the report was written. Check `services_scanned` and `services_with_warnings` to see what the tool found. If you see `PARTIAL`, check which folder was skipped.

The scan saves `report.md` and `report.json` together in a new folder under `~/Desktop/Mac-Automation-Doctor-Free-Reports/`. Use `--output DIR` to choose a folder. With `--stdout`, Terminal displays the report in place of the summary lines and both files are still saved.

## Common problems this can help investigate

- “My LaunchAgent works in Terminal but not in launchd.”
- “`launchctl bootstrap` failed and the error is not useful.”
- “My script cannot find a command when launchd runs it.”
- “My LaunchAgent writes no log/output.”
- “The plist looks right but the executable or directory is missing.”
- “Two jobs appear to be using the same label.”

## Free and the current $9 release

Start with **Free** for jobs in your own `~/Library/LaunchAgents`. It’s a source-visible Python utility. You get Markdown and JSON reports with a snapshot of memory, swap and disk space.

The separate paid [Mac Automation Doctor v1 release on itch.io](https://cenluma.itch.io/mac-automation-doctor) costs **$9 or more**. The recommended paid download is `mac-automation-doctor-v1.0.2.zip`. It expands the scan to the current user's `~/Library/LaunchAgents`, `/Library/LaunchAgents`, and `/Library/LaunchDaemons`. Running it with `--include-apple` also scans `/System/Library/LaunchAgents` and `/System/Library/LaunchDaemons`. It checks duplicate labels across the scopes it scans and includes the same local memory, swap, and home-disk summary plus JSON/Markdown reports.

Paid 1.0.2 compares the actual `Label` values in readable files. If you’re looking at an older report, recheck any duplicates. Older versions could treat a filename as the job label. A job name can also appear in two different launchd domains without causing a conflict.

The paid ZIP contains Python source and documentation. It requires Terminal and Python 3 at `/usr/bin/python3`. It has no signed app, interactive HTML report, scan history or sanitized support export.

[See a sample paid report with two jobs that share a name](https://cenluma.com/mac-automation-doctor-report/). The example uses fictional data.

AI helped with code, documentation and tests. The scan runs locally without calling an AI service.

## Privacy and safety

Since version 1.0.2, Free no longer asks your Mac to list Shortcuts. Older Free JSON reports can include the first Shortcut name. Review both report files for job names, paths and other personal details before sharing. The scan sends no reports to Cenluma. Your Mac may sync the Desktop. Choose a folder outside cloud sync with `--output DIR` if you want reports to stay on one device.

## Scope

Use these reports to check files on disk. For an app-managed helper or an issue involving device management, ask the app publisher or your Mac administrator.

## License / terms

See [TERMS.md](TERMS.md) for license and usage terms.

---

Built by [Cenluma](https://cenluma.com/).
