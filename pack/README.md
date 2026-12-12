# Mac Automation Doctor Free 1.0.3

Mac Automation Doctor Free is a local, read-only diagnostic for macOS background automation. It checks the current user's `~/Library/LaunchAgents` folder and saves Markdown and JSON reports locally.

## What the Free edition checks

- LaunchAgent property-list syntax and configuration problems
- Missing executables and invalid program settings
- Exact duplicate `Label` values within the current user's LaunchAgents
- Missing working directories and missing parent folders for standard output and error logs
- Path and permission warnings to review before changing a job
- A local system snapshot with macOS version, memory pressure, swap, home-disk space, load average, and common runtime availability

Free scans only `~/Library/LaunchAgents`. It does not scan `/Library/LaunchAgents`, `/Library/LaunchDaemons`, or Apple's `/System/Library` folders.

## Run it

The ZIP extracts into a folder named `mac-automation-doctor-free`. If you double-clicked the ZIP in Finder, find the extracted folder, open Terminal, type `cd ` (including the space), drag that folder into Terminal, and press Return. Then run:

```sh
/usr/bin/python3 mac_automation_doctor_free.py
```

If you prefer to unzip from Terminal and saved the standard release ZIP in Downloads, run:

```sh
cd ~/Downloads
unzip -q mac-automation-doctor-free.zip
cd mac-automation-doctor-free
/usr/bin/python3 mac_automation_doctor_free.py
```

Python 3.9 or newer is required. By default, reports are saved under `~/Desktop/Mac-Automation-Doctor-Free-Reports/`. Open the newest folder and review `report.md` and `report.json`. You can also pass `--output DIR` to choose a report folder or `--stdout` to print the Markdown report in Terminal.

Open the file shown after `report_md=`. `PASS` means the report was written. Read `services_scanned` and `services_with_warnings` to see what the tool found. With `--stdout`, Terminal shows the report instead of those summary lines. Both files are still saved.

## What changed in 1.0.3

- If the tool cannot list your LaunchAgents folder, the report marks the scan incomplete and Terminal shows `PARTIAL` in the standard summary. A missing folder is normal on a Mac with no user LaunchAgents.

- Duplicate checks compare the original, nonblank `Label` strings in readable jobs, including spaces. A filename never supplies a label. The JSON `label` is null when the label is missing, invalid or unreadable. Use the plist path to find the file.
- An explicit `Program` needs an absolute path beginning with `/`. A relative first entry in `ProgramArguments` can be valid when `Program` is absent. Free leaves that location unverified. It never searches your Terminal session's PATH or current folder for a job's program.
- A literal `~` in a job setting is left unexpanded. In the report, a path inside your home directory can also be shortened to `~/…` for privacy. Check the original file if you see a warning. In JSON, `program.kind` distinguishes an absolute path from a command or relative path.
- For working directories and log parents, the report distinguishes a missing folder from a file in its place. A check marked unverified means the tool could not establish the location or inspect it. JSON uses null for unknown existence. Log checks cover the parent folder only.

The checks describe files at scan time. They cannot establish whether a job loaded or ran successfully.

## What changed in 1.0.2

- Runtime checks locate the tools without starting them. The scan no longer asks for your Shortcuts list. Older Free JSON reports can contain the first Shortcut name. Review old files before sharing.
- In the JSON system snapshot, `console_user` says "not collected", `path_dirs` lists only common command folders found on PATH, and runtime `version_info` is null. A command's location can still appear.
- A `KeepAlive` setting with an unsupported value now gives `keep_alive_unreported` and a null field for that job. Standard Boolean settings and condition maps are preserved. A date or a binary value here could previously stop both reports.

## Separate paid Mac Automation Doctor v1

The separate [Mac Automation Doctor v1](https://cenluma.itch.io/mac-automation-doctor) is a different ZIP, not an upgrade switch inside this Free tool. It scans the current user's `~/Library/LaunchAgents`, `/Library/LaunchAgents`, and `/Library/LaunchDaemons`. Its `--include-apple` option also scans `/System/Library/LaunchAgents` and `/System/Library/LaunchDaemons`. It checks duplicate labels across the scopes it scans and creates JSON and Markdown reports with local memory, swap, and home-disk information.

The paid v1 does not include interactive HTML reports, historical comparisons or diffs, sanitized support-bundle export, or automatic repairs. Its download is Python source and documentation in a ZIP, not a signed macOS app. This Free ZIP does not contain the paid v1 files.

## Privacy and safety

The diagnostic runs locally. It makes no network or AI/model calls, uses no telemetry, and does not use `sudo`, change launchd settings, unload services, kill processes, or apply repairs. Both reports can contain job labels, file paths or other identifying details. The JSON can also include conditions from KeepAlive. Review each file before sharing it.

AI assisted with the code, documentation and tests for this update. It does not make network or AI/model calls at runtime.

## Terms

See [TERMS.md](TERMS.md).
