# Mac Automation Doctor Free

Mac Automation Doctor Free is a local, read-only diagnostic for macOS background automation. It checks the current user's `~/Library/LaunchAgents` folder and saves Markdown and JSON reports locally.

## What the Free edition checks

- LaunchAgent property-list syntax and configuration problems
- Missing or invalid executable references
- Duplicate labels within the current user's LaunchAgents
- Missing working, output, or log directories
- Path, runtime-context, and permission issues that may prevent expected execution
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

## Separate paid Mac Automation Doctor v1

The separate [Mac Automation Doctor v1](https://cenluma.itch.io/mac-automation-doctor) is a different ZIP, not an upgrade switch inside this Free tool. It scans the current user's `~/Library/LaunchAgents`, `/Library/LaunchAgents`, and `/Library/LaunchDaemons`. Its `--include-apple` option also scans `/System/Library/LaunchAgents` and `/System/Library/LaunchDaemons`. It checks duplicate labels across the scopes it scans and creates JSON and Markdown reports with local memory, swap, and home-disk information.

The paid v1 does not include interactive HTML reports, historical comparisons or diffs, sanitized support-bundle export, or automatic repairs. Its download is Python source and documentation in a ZIP, not a signed macOS app. This Free ZIP does not contain the paid v1 files.

## Privacy and safety

The diagnostic runs locally. It makes no network or AI/model calls, uses no telemetry, and does not use `sudo`, change launchd settings, unload services, kill processes, or apply repairs. Reports can contain your console username, job labels, and file paths. Review the reports before sharing them.

AI assistance supported drafting, organization, and testing. It does not make network or AI/model calls at runtime.

## Terms

See [TERMS.md](TERMS.md).
